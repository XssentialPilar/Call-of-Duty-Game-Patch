# Playing with a controller

[Version 1.7.0](https://github.com/XssentialPilar/Call-of-Duty-Game-Patch/releases/tag/v1.7.0) adds controller input to campaign and multiplayer in Call of Duty 1.5 and United Offensive 1.51. [Install the patch](INSTALL.md) and start the game from its usual shortcut.

## Setup

Go to **Options → Controls → Gamepad**. In Spanish, open **Opciones → Controles → Mando**. **Button guide** shows the controls available to the current client in the Move and Shoot tabs.

The first **Gamepad** row controls how prompts follow input. **Automatic** selects icons after controller activity and brings back desktop labels for keyboard and mouse play. **Always show icons** (Spanish **Siempre con iconos**) keeps the selected button artwork even if a remapper sends keyboard events or the controller is disconnected. Keyboard and mouse controls remain available. **Off** disables the new input path.

Each client uses one controller at a time. **Controller slot → Automatic** looks for input on up to four slots. Let go of the sticks, triggers and buttons first, then press a button on the controller you want to use. You can also choose slot 1–4 with the mouse. In automatic mode, release the current controller and press a button or move the left stick past 60% of its range on a second controller that has been at rest. A drifting stick, a held button during reconnection or a second pad pressed during an active command cannot take over. A slot can be reused after a disconnect. Release the controls after reconnecting or switching back to the game.

Existing keyboard and mouse bindings stay in place. Use them to recover from an empty slot or disabled input. An explicitly enabled legacy WinMM joystick takes priority. Set `in_joystick 0` to use the new input path.

The client loads [CoDGamepad.dll](../renderer/devices/README.md) beside its executable. This private 32-bit module includes SDL 3.4.22 and 874 Windows mapping entries. If the module cannot load or initialize, the client tries system XInput. An empty slot alone never triggers this fallback. Detection depends on the driver, connection and any adapter or virtual controller in use. The mapping count describes the database. Physical device coverage still needs testing. See the [vibration audit](VIBRATION.md) for the separate status of vibration.

## Button icons and prompts

Leave **Button icons** on **Automatic** (`cd_padHud 0`) to follow the detected model. An unknown model or the XInput fallback uses Xbox 360 symbols. If a driver presents the wrong model, choose a profile below. This overrides the artwork while keeping the same slot and physical button positions. For example, the bottom face button is A on Xbox, Cross on PlayStation and B on Nintendo.

| `cd_padHud` | Button profile | `cd_padHud` | Button profile |
| --- | --- | --- | --- |
| 1 | Xbox 360 | 10 | Joy-Con |
| 2 | Xbox One | 11 | Switch 2 Pro |
| 3 | Xbox Series | 12 | Joy-Con 2 |
| 4 | DualShock 3 | 13 | Wii U Pro |
| 5 | DualShock 4 | 14 | Wii U GamePad |
| 6 | DualShock 4 V2 | 15 | Steam Deck |
| 7 | DualSense | 16 | Steam Controller |
| 8 | DualSense Edge | 17 | Steam Controller 2 |
| 9 | Switch Pro | | |

The 17 profiles describe how controls are displayed. Selecting a profile cannot add a missing driver or enable a controller that Windows and SDL cannot read.

| Where | What to expect |
| --- | --- |
| **Button guide** | Icons show the selected layout and the actions available in the current game and mode. A plus sign joins buttons pressed together. |
| Campaign mission start and multiplayer server information | With controller input active, the bottom face button appears beside a localized start or continue prompt. The original mouse prompt returns when you click. |
| During play | Supported binding requests, training instructions, pickups, skip and respawn prompts show inline icons. The display resolves the current controller and layout when drawing each message. The engine still handles keyboard bindings. |
| Campaign completion and death | Select appears with the lower face button. Back appears on the death screen, where Escape is supported. |

### Switching devices during training

In automatic mode the campaign keeps the last active controller while you take a screenshot or switch windows. Releasing the controls on return re-arms gameplay. A different or disconnected device still has to be selected normally. A keyboard action or mouse click during play can switch the hints back after 100 ms without controller input. This short delay affects the labels only. Function keys, system shortcuts and key repeats alone do not switch the labels.

In the default layout, hold the left trigger to aim, click the right stick to strike, tap the west button to reload or hold it to interact. The small stance instructions beside the compass use the same icon as the training text, even if two keyboard keys share that command. If the controller connects after the training text appears, the existing message can still change to icons. Spanish stance, aiming and pickup instructions also update the verb when switching devices during a cue. At the wire obstacle, hold the stance button to go prone. A short press crouches.

## Menus

Move the cursor with the movement stick. Scroll with either shoulder button or the look stick. In Gamepad settings use the D-pad up and down to choose a row, then left and right to change its value. The cursor follows the selected row. In other menus the arrows follow the game's navigation rules. Use the cursor for mouse-only widgets. Text entry and keyboard rebinding still require the keyboard.

| Menu action | Face button | Xbox | PlayStation | Nintendo |
| --- | --- | --- | --- | --- |
| Click | Bottom | A | Cross | B |
| Back | Right | B | Circle | A |
| Enter | Left | X | Square | Y |
| Tab | Top | Y | Triangle | X |

## Default layout

| Action | Xbox | DualShock 4 |
| --- | --- | --- |
| Move and look | Left and right sticks | Left and right sticks |
| Stand or jump | A | Cross |
| Crouch or stand | Tap B | Tap Circle |
| Go prone or stand from prone | Hold B for 300 ms | Hold Circle for 300 ms |
| Previous weapon | Tap LB | Tap L1 |
| Next weapon | RB or Y | R1 or Triangle |
| Reload | Tap X | Tap Square |
| Use, pick up or swap a weapon | Hold X for 250 ms | Hold Square for 250 ms |
| Aim and fire | LT, RT | L2, R2 |
| Melee | RS | R3 |
| Change fire mode, pistol | D-pad up, down | D-pad up, down |
| Lean left or right | D-pad left or right | D-pad left or right |
| Objectives or scoreboard, pause | Back, Start | Share, Options |
| Run in base campaign or sprint in UO | LS | L3 |
| Primary, second weapon | LB + A or B | L1 + Cross or Circle |
| Select a grenade | LB + D-pad up | L1 + D-pad up |
| MP quick chat | LB + LS | L1 + L3 |
| MP vote yes or no | Hold Back, then press A or B | Hold Share, then press Cross or Circle |
| UO MP map | LB + RS | L1 + R3 |
| UO MP smoke | LB + D-pad down | L1 + D-pad down |
| UO MP satchel, binoculars | LB + left or right | L1 + left or right |

**Cycling weapons.** L1 and R1 (LB and RB) follow the game's mouse wheel order, including grenades when available. Triangle (Y) also advances one step. L1 steps back when you release it. For a shortcut, hold L1 and press the second button. You can release either button first without stepping back. After selecting a grenade, use fire to throw it.

**Swapping weapons.** Face the weapon until the pickup prompt appears, then hold Square (X) to use the game's swap action. Release before 250 ms to reload instead. Holding the button never queues a reload on release.

**Stance.** The player crouches as soon as you press the stance button. A short press from crouch returns to standing. The stand/jump button cancels a pending prone transition.

Tactical exchanges the entire stance button with melee. Left-handed exchanges the triggers, bumpers, stick clicks and their combinations. Swapping the analog axes is a separate setting. Running in the base campaign uses the patch's existing run feature. The original multiplayer client has no sprint command.

For the scoreboard and vote modifier, use Select on DualShock 3 or Create on DualSense. A touchpad click also works on DualShock 4 and DualSense when SDL reports the control. These extra inputs follow the detected device even if you override its artwork.

## Settings saved by each client

| Variable | Choices | Default |
| --- | --- | --- |
| cd_pad | 0 off, 1 automatic, 2 always show controller icons | 1 |
| cd_padSlot | 0 automatic, 1–4 manual | 0 |
| cd_padHud | 0 automatic, 1–17 manual [button profile](#button-icons-and-prompts) | 0 |
| cd_padLayout | 0 default, 1 tactical, 2 left-handed | 0 |
| cd_padSticks | 0 normal, 1 swap | 0 |
| cd_padLook | 1–10 | 5 |
| cd_padInvert | 0 normal, 1 inverted pitch | 0 |
| cd_padDead | 10–30 percent in steps of five | 20 |

## Verification

The [build checks](BUILD.md#tests-run-by-the-build) cover four virtual controllers, input state transitions, all three layouts in each of the four clients, the 13 language slots and eight artwork sizes for all 17 profiles. A generated menu can pass these checks and still need adjustment with a particular font or screen size.

To inspect the original resources, run `python -B renderer/prompt_audit.py "$gameRoot"` from the repository root. Its findings describe the stock archives, which the patch leaves untouched. Run `python -B renderer/test_prompt_formats.py "$gameRoot"` to check the Spanish repairs applied at lookup time.

Use the following checklist to verify a physical controller on your system.

1. Check automatic detection and a manual profile over each available connection. Switch controllers in the same slot and compare the guide, campaign start and multiplayer continue icons with the actual bottom button.
2. Switch applications with a trigger held. Disconnect while moving, reconnect with a stick off center and verify that releasing it rearms input without repeating actions.
3. Check training instructions, skip and respawn prompts, quick chat, the scoreboard and a real server vote. Try dual keyboard assignments, alternate keyboard layouts, server restrictions, save/load and return from pause.
4. Verify the guide and start prompts in each installed language at the smallest supported resolution. Switch back to the mouse and confirm that the original click target still works.
5. With a grenade in your inventory, cycle both ways and compare the order with the mouse wheel. Check each grenade shortcut in both release orders. At a weapon pickup, tap reload and then hold to swap. Repeat with the left-handed layout.
