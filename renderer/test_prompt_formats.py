"""Compile the generated adapter and check it against synthetic or installed data.

Run python -B renderer/test_prompt_formats.py [GAME]. Supplying the Spanish
Deluxe game root also checks all known references against their English markers.
The test runner is temporary. Game text travels over stdin, never into source.
"""
import argparse
from collections import Counter
from pathlib import Path
import re
import subprocess
import tempfile

import prompt_audit
from prompt_formats import RULES, write_header


DRIVER = r"""
#include "prompt_formats.hpp"
#include <cstdio>
#include <cstring>

static bool check() {
    using prompt_formats::repair;
    const char* key = "@gmi_game_vehicle_hint";
    const char* text = "x [Usar] y";
    const char* fixed = "x [{+activate}] y";
    char result[80] = {};
    for (int i = -1; i < 15; ++i) {
        if (i != 4 && repair(i,key,text,result,sizeof result) != text) return false;
    }
    if (repair(4,nullptr,text,result,80) != text ||
        repair(4,key,nullptr,result,80) ||
        repair(4,key,text,nullptr,80) != text ||
        repair(4,key,text,result,0) != text ||
        repair(4,key,text,result,std::strlen(fixed)) != text || result[0] ||
        repair(4,key,text,result,std::strlen(fixed)+1) != result ||
        std::strcmp(result,fixed)) return false;
    if (repair(4,key,result,result,sizeof result) != result) return false;
    char large[1100];
    std::memset(large,'X',sizeof large);
    std::strcpy(large+1060,"[USAR]");
    if (repair(4,key,large,result,80) != large) return false;
    return true;
}
int main() {
    if (!check()) return 1;
    char key[128], encoded[4096], value[2048], out[2048];
    while (std::scanf("%127s %4095s", key, encoded)==2) {
        int n = 0;
        for (int i=0; encoded[i]; i+=2) {
            unsigned x;
            if (!encoded[i+1] || std::sscanf(encoded+i,"%2x",&x)!=1) return 2;
            value[n++] = char(x);
        }
        value[n] = 0;
        std::memset(out,0,sizeof out);
        const char* s = prompt_formats::repair(4,key,value,out,sizeof out);
        if (s != out && out[0]) return 3;
        if (prompt_formats::repair(4,key,s,value,sizeof value) != s) return 4;
        std::printf("%d ",s==out);
        while (*s) std::printf("%02x",static_cast<unsigned char>(*s++));
        std::puts("");
    }
}
"""


def synthetic_cases():
    key = "GMI_GAME_VEHICLE_HINT"
    for source in ("[USAR] [USAR]", "[USAR] %s", "[USAR] [{+activate}]",
                   "[USAR]", "[USAR", "[USUARIO]", "[%s]", "[{+activate}]",
                   "x [USAR] y ]", "x [USAR] y {", "x [USAR] y %"):
        if source == "[USAR]":
            yield key, source, "[{+activate}]"
        else:
            yield key, source, source
    for other in (key+"X", key[:-1], "GMI_GAME", "OTHER_VEHICLE_HINT"):
        yield other, "x [USAR] y", "x [USAR] y"
    ref = "RE_PRESS_TO_PICKUP_GENERIC"
    for source in ("x el %s", "[{+activate}] el %s extra", "[{+attack}] el %s",
                   "[{+activate}] %s el %s", "[{+activate}] el objetivo", "[{+activate}] el %"):
        yield ref, source, source
    yield "RE_PRESS_TO_PICKUP", "[{+activate}] el %s", "[{+activate}] el %s"
    for name, kind in RULES.items():
        if kind == "Objective":
            yield name, "[{+activate}] el %s", "[{+activate}] el objetivo"
        else:
            replacement = "[%s]" if kind == "Argument" else "[{+activate}]"
            yield name, "A [UsAr] B", f"A {replacement} B"


def installed_cases(game):
    seen = set()
    for folder in ("main", "uo"):
        files = prompt_audit.load_files(game / folder)
        for path, (_, body) in sorted(files.items()):
            if not path.startswith("localizedstrings/spanish/"):
                continue
            for record in prompt_audit.strings(body):
                key = Path(path).stem.upper() + "_" + record["ref"]
                if key not in RULES:
                    continue
                if key in seen:
                    raise ValueError(f"Ambiguous reference: {key}")
                seen.add(key)
                original = record["spanish"]
                reference = prompt_audit.tokens(record["english"])
                if RULES[key] == "Objective":
                    expected = re.sub(r"%s$", "objetivo", original)
                else:
                    token = "[%s]" if RULES[key] == "Argument" else "[{+activate}]"
                    expected = re.sub(r"\[usar\]", token, original, flags=re.I)
                if prompt_audit.tokens(expected) != reference:
                    raise ValueError(f"Unexpected reference signature: {key}")
                yield key, original, expected
    missing = set(RULES) - seen
    if missing:
        raise ValueError(f"Missing Spanish Deluxe references: {sorted(missing)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path, nargs="?")
    parser.add_argument("--compiler", default="i686-w64-mingw32-clang++")
    args = parser.parse_args()
    cases = list(synthetic_cases())
    if args.game:
        cases.extend(installed_cases(args.game))
    payload = "".join(f"{key} {value.encode('latin1').hex()}\n" for key, value, _ in cases)
    with tempfile.TemporaryDirectory(prefix="cod1-prompts-") as tmp:
        stage = Path(tmp)
        write_header(stage / "prompt_formats.hpp")
        runner = stage / "check.exe"
        subprocess.run([args.compiler, "-std=c++17", "-Os", "-static", "-Wall", "-Wextra",
                        "-Werror", "-x", "c++", "-", "-o", str(runner)], cwd=stage,
                       input=DRIVER, text=True, check=True, timeout=45)
        result = subprocess.run([runner], cwd=stage, input=payload, text=True, check=True,
                                stdout=subprocess.PIPE, timeout=15)
    for (key, value, expected), actual in zip(cases, result.stdout.splitlines(), strict=True):
        if actual != f"{int(value != expected)} {expected.encode('latin1').hex()}":
            raise ValueError(f"Wrong corrected value or fallback for {key}")
    print(f"OK: {len(cases)} cases, {len(RULES)} rules, {dict(Counter(RULES.values()))}")


if __name__ == "__main__":
    main()
