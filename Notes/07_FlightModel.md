# TX16S EdgeTX Model for the PX4 X500

This guide creates the dedicated RadioMaster TX16S MK3 model used to control the project's
Holybro X500 v2 through the XR4 ExpressLRS receiver and Pixhawk 6X. It begins after EdgeTX
and the transmitter's internal ExpressLRS module have been updated.

The result is deliberately simple: EdgeTX passes four sticks and four switches to PX4 as
independent RC channels. PX4 performs the quadrotor mixing and assigns the switches to flight
modes and safety functions later in QGroundControl.

Do **not** use an EdgeTX airplane, helicopter, or multirotor mixer wizard for this model. Do
not use the EdgeTX **Flight Modes** page to configure PX4 flight modes. Those are separate
EdgeTX features and are not needed for this aircraft.

## Safety boundary

- Keep all propellers removed throughout transmitter, receiver, and QGroundControl setup.
- Do not power the XR4 without both of its antennas installed.
- Keep the flight battery disconnected while creating and checking the EdgeTX model.
- Treat switch names such as `Arm`, `Return`, and `Kill` as labels only until they are
  explicitly assigned and tested in PX4.
- Never assume a switch is safe from its name or physical position. Verify the channel value
  in EdgeTX and its interpreted function in QGroundControl.
- The final kill control should have a physical switch guard or equivalent protection against
  accidental activation.

## Terminology

EdgeTX routes each control through three relevant layers:

1. **Input:** a stick definition, optionally with rates or curves;
2. **Mix:** maps an input or physical switch to an RC channel;
3. **Output:** the final channel value sent to the ExpressLRS module.

This model uses neutral inputs, one simple mix per channel, and unmodified outputs. There are
no dual rates, expo, custom curves, subtrims, delays, or complex mixes in the initial baseline.

## Baseline channel map

This guide assumes the common **Mode 2** stick arrangement: throttle/yaw on the left gimbal
and pitch/roll on the right gimbal.

| RC channel | Project function | TX16S control | Intended PX4 use |
|---|---|---|---|
| `CH1` | Roll | right stick left/right | roll axis |
| `CH2` | Pitch | right stick up/down | pitch axis |
| `CH3` | Throttle | left stick up/down | throttle axis |
| `CH4` | Yaw | left stick left/right | yaw axis |
| `CH5` | Arm | `SF`, two positions | arm/disarm and ExpressLRS arm status |
| `CH6` | Mode | `SA`, three positions | flight-mode selection |
| `CH7` | Return | `SE`, three positions | Return at one extreme |
| `CH8` | Kill | `SG`, three positions | motor kill at one extreme |

Use the following physical convention:

| Switch | Up | Middle | Down |
|---|---|---|---|
| `SA` | Stabilized | Altitude | Position |
| `SF` | Disarmed | — | Armed |
| `SE` | Normal | unused | Return |
| `SG` | Normal | unused/safe | Kill |

`SE` and `SG` are retained switches: an activated Return or Kill command stays selected.
The spring-loaded `SH` switch is intentionally left unused in the initial model.
Keep arm on `CH5`: in ExpressLRS Hybrid/Wide switch mode, this channel is a two-position
arm channel sent in every packet. A three-position mode switch on `CH5` would lose its
middle position over the RF link.

The position names above are the desired operating convention, not proof of the transmitted
values. QGroundControl configuration and propeller-free tests establish the real behaviour.

### What the three flight modes do

These are PX4 multicopter modes, not EdgeTX flight modes. All three use the same sticks; the
difference is what PX4 controls when the sticks are centered:

| `SA` | Mode | When roll/pitch are centered | When throttle is centered | Required estimate |
|---|---|---|---|---|
| Up | **Stabilized** | Levels the aircraft, but does not brake or hold horizontal position | Does **not** hold altitude; the pilot manages thrust | Attitude; no position fix required |
| Middle | **Altitude** | Levels the aircraft, but momentum and wind can still cause drift | Holds the current altitude | Attitude and altitude; no GPS fix required |
| Down | **Position** | Brakes and holds horizontal position, including against wind within the aircraft's limits | Holds the current altitude | Valid position and altitude estimates; normally GNSS outdoors on this build |

In Stabilized mode, roll/pitch command tilt and the throttle stick controls thrust. A level
aircraft can still drift, and centering throttle is not a promise of hovering. Altitude mode
adds height hold: moving throttle away from center commands climb or descent, but it does
not stop horizontal drift. Position mode adds horizontal braking and position hold; moving
roll/pitch commands horizontal motion rather than a fixed tilt angle.

Position is generally the easiest mode for a first controlled hover **after** GNSS, compass,
and position-estimator health have been verified. PX4 may reject Position mode when its
position estimate is unavailable or unreliable (for example indoors). Altitude and
Stabilized remain pilot-controlled modes, not automatic rescue actions; switching to either
requires the pilot to manage horizontal drift, and switching to Stabilized also requires
manual throttle management. Test the switch mapping without propellers, and do not use a
mode switch as a substitute for configuring and testing PX4 failsafes.

## 1. Create and name the model

1. Power on the TX16S with throttle fully low and all switches in their safe positions.
2. Long-press `MDL` to open **Manage Models**.
3. Select **New Model**.
4. Choose **Blank Model**.
5. Select the newly created model.
6. Short-press `MDL` to open **Model Settings**.
7. On **Model Setup**, name the model `X500-PX4-01`.

Do not select a model wizard. A blank model may already contain the standard four stick
inputs and mixes; inspect them rather than creating duplicates.

## 2. Configure the ExpressLRS RF path

On **Model Settings → Model Setup**, configure:

| Setting | Value |
|---|---|
| Internal RF | enabled |
| Internal RF mode | `CRSF` |
| Channel range | `CH1–CH16` |
| Receiver number | a unique value, initially `01` |
| External RF | `Off` |

The internal RF section is active when its button is highlighted. If `CRSF` is not available,
check **Radio Settings → Hardware → Internal RF Type** against the actual TX16S MK3 manual
and hardware. Do not change unrelated hardware settings.

The receiver number is a model identifier used by EdgeTX/ExpressLRS. Keep it unique for this
aircraft. Leave ExpressLRS **Model Match** disabled during initial binding and commissioning;
enable and test it only after the ordinary link works reliably.

ExpressLRS binding is handled through its Lua script, Web UI, and configured binding phrase.
It is separate from creating the EdgeTX channel model.

## 3. Check or create the four stick inputs

Open **Model Settings → Inputs**. A new model will commonly contain these entries:

```text
I1:Ail
I2:Ele
I3:Thr
I4:Rud
```

If they exist, edit rather than duplicate them. Use this baseline:

| Input | Source | Weight | Offset | Curve/expo | Trim |
|---|---|---:|---:|---:|---|
| `Ail` | aileron stick | 100% | 0% | 0% | off |
| `Ele` | elevator stick | 100% | 0% | 0% | off |
| `Thr` | throttle stick | 100% | 0% | 0% | off |
| `Rud` | rudder stick | 100% | 0% | 0% | off |

Disable trim contribution for all four axes. PX4 should receive stable centers, and a
multicopter should not be trimmed with the transmitter trim buttons. Center the physical trim
indicators as an additional check.

If these inputs do not exist, add one line for each source using the values in the table.
Leave switch inputs out of this page; the switches can be used directly as mixer sources.

## 4. Configure the channel mixes

Open **Model Settings → Mixes**. Configure exactly one mix on each of the first eight
channels:

| Channel | Name | Source |
|---|---|---|
| `CH1` | `Roll` | `I:Ail` |
| `CH2` | `Pitch` | `I:Ele` |
| `CH3` | `Throt` | `I:Thr` |
| `CH4` | `Yaw` | `I:Rud` |
| `CH5` | `Arm` | physical switch `SF` |
| `CH6` | `Mode` | physical switch `SA` |
| `CH7` | `Return` | physical switch `SE` |
| `CH8` | `Kill` | physical switch `SG` |

Use these settings for every mix:

| Mix setting | Value |
|---|---|
| Weight | 100% |
| Offset | 0% |
| Curve | none |
| Switch condition | none |
| Multiplex | `Add` |
| Delay up/down | 0 |
| Slow up/down | 0 |

To add a switch channel:

1. Select the empty channel and choose **Add Mix**.
2. Select the **Source** field.
3. Move the intended physical switch so EdgeTX detects it.
4. Confirm the detected source and enter the channel name.
5. Leave the separate **Switch** condition field empty.

The physical switch is the mix's **Source**. The optional **Switch** field merely controls
when a mix line is active and is not needed here.

## 5. Check the outputs

Open **Model Settings → Outputs**. For `CH1` through `CH8`, keep:

| Output setting | Value |
|---|---|
| Minimum | -100% |
| Maximum | +100% |
| Subtrim | 0 |
| Offset/center adjustment | 0 |
| Custom curve | none |
| Extended limits | off |

Do not use output subtrim to fix stick centers. A significant center error indicates that the
gimbals need EdgeTX hardware calibration or that the input/mix is incorrect.

Do not invert roll, pitch, or yaw merely from intuition. Their required directions will be
shown during QGroundControl Radio Setup. The throttle convention can be checked immediately:

- throttle fully down must be approximately `-100%`;
- throttle fully up must be approximately `+100%`.

If this throttle result is reversed, invert `CH3` in **Outputs**, then verify it again.

## 6. Verify the model in Channel Monitor

Long-press `TELE` to open **Channel Monitor**. Depending on the EdgeTX layout, a short press
of `MDL` from Model Settings may also open it.

Move only one control at a time and record the result:

| Test | Expected result |
|---|---|
| right stick left/right | only `CH1` moves |
| right stick up/down | only `CH2` moves |
| left stick down/up | only `CH3` moves, from about -100 to +100 |
| left stick left/right | only `CH4` moves |
| `SF` through both positions | `CH5` switches between about -100 and +100 |
| `SA` through all positions | `CH6` shows about -100, 0, +100 |
| `SE` through all positions | `CH7` shows about -100, 0, +100 |
| `SG` through all positions | `CH8` shows about -100, 0, +100 |

Centered roll, pitch, and yaw should be approximately zero. Minor numerical variation is
normal; a material offset requires gimbal calibration, not subtrim.

The signs of roll, pitch, yaw, and switch positions are not yet authoritative. Their final
directions and thresholds are established in QGroundControl. Low throttle must already be
`-100%`.

Do not proceed if moving one control changes an unintended channel or if multiple mixes exist
on a channel unexpectedly.

## 7. Configure startup warnings

On **Model Setup → Preflight Checks**:

1. Enable the throttle-state warning.
2. Put throttle fully low.
3. Put `SF` in the intended Disarmed position.
4. Put `SE` in its Normal/non-Return position.
5. Put `SG` in its Normal/non-Kill position.
6. Optionally put `SA` in the intended Stabilized position.
7. Configure the switch-position warnings to require those safe positions.

Power-cycle the transmitter and deliberately test the warnings:

- raise the throttle before startup and confirm a warning appears;
- put `SF` in the proposed Armed position and confirm a warning appears;
- put `SE` in Return and confirm a warning appears;
- put `SG` in Kill and confirm a warning appears.

A warning can normally be acknowledged and bypassed, so it is a last line of defence rather
than proof that the aircraft is safe.

## 8. Optional audible indications

After the channel monitor tests pass, audible indications may be added under **Model Settings
→ Special Functions**. Useful candidates are:

- a warning sound while `SF` is in the proposed Armed position;
- a spoken or distinctive warning while `SE` is in Return;
- a repeating urgent warning while `SG` is in Kill.

Choose triggers that match the verified physical switch positions. Test each sound with the
receiver and aircraft unpowered. Spoken labels aid situational awareness but never replace
the physical-position check or QGroundControl indication.

## 9. Check the internal ExpressLRS module

With `X500-PX4-01` selected:

1. Press `SYS` and open the **ExpressLRS** Lua script.
2. Confirm that the script communicates with the internal module.
3. Record the module firmware version, commit, device target, and regulatory domain.
4. For the initial 2.4 GHz link, set `RF Band` to `2.4GHz`, `Packet Rate` to `150Hz`,
   `Switch Mode` to `Hybrid`, `Telem Ratio` to `Std`, and `Link Mode` to `Normal` if shown.
   `X-Band` transmits on both sub-GHz and 2.4 GHz; `900MHz` uses sub-GHz alone. Neither is
   part of this initial baseline. `3.4.0` is an ExpressLRS firmware version, not a 3.4 GHz
   band. If the screen literally offers `3.4GHz`, stop and confirm the menu/version rather
   than selecting it. Keep both TX antennas installed.
5. Confirm maximum TX power remains 10 mW for the initial project baseline.
6. Confirm higher-power unlocking remains disabled.
7. With the XR4 linked, open `Other Devices` and set its `Tlm Power` to `10mW` explicitly;
   leave `MatchTX` off. The XR4 follows the compatible TX band after synchronizing, so there
   is no separate `RF Band` choice on the receiver for this baseline. Verify its CRSF output
   and the matching firmware major version, binding phrase, and EU domain. Do not change the
   band or packet rate in flight: either change disconnects the link.

This profile assumes the physical TX16S and XR4 are the LBT/EU variants and both have the
appropriate `EU_CE_2400` firmware option. The Lua `RF Band` selector does not change the
firmware regulatory domain. See [Stage 7](06_Setup.md) before transmitting.

The TX16S model can be completed and checked without an active receiver. When the XR4 is
later powered, install both antennas first and verify that it has compatible official
ExpressLRS firmware, the applicable EU domain, and the same binding phrase. Do not record the
secret binding phrase in the project repository.

## 10. Bind and validate the XR4

Perform this only on a propeller-free bench setup:

1. Fit and inspect both XR4 antennas.
2. Power the receiver from a verified, current-limited supply or through the approved
   aircraft wiring stage.
3. Select `X500-PX4-01` on the transmitter before enabling the link.
4. Confirm the transmitter and receiver bind automatically using the configured phrase, or
   use the documented ExpressLRS bind method.
5. Confirm a stable link and plausible link-quality/telemetry indications.
6. Power-cycle both ends and confirm they reconnect.
7. Turn off the transmitter and verify later in QGroundControl that PX4 observes RC loss;
   holding the last channel values is not an acceptable receiver failsafe.

Leave ExpressLRS Model Match off for this first link test. After the complete QGroundControl
radio setup works, enable Model Match for this receiver number, power-cycle both ends, and
confirm:

- the XR4 connects when `X500-PX4-01` is selected;
- the XR4 does not connect when an unrelated transmitter model is selected;
- reselecting `X500-PX4-01` restores the link.

## 11. Complete the mapping in QGroundControl

Creating the EdgeTX model does not configure PX4. After the XR4 is wired to Pixhawk
`TELEM3`, PX4 is configured for CRSF, and the aircraft remains propeller-free:

1. Open **QGroundControl → Vehicle Setup → Radio**.
2. Run the complete radio calibration.
3. Follow the prompts to identify roll, pitch, throttle, and yaw.
4. Verify minimum, center, and maximum values are reached cleanly.
5. Correct a reversed primary axis in the corresponding EdgeTX output, then repeat the
   calibration. Do not swap the semantic channel labels to conceal a reversed direction.
6. Assign `CH5` to arm/disarm.
7. Assign `CH6` to the intended three PX4 flight modes.
8. Assign `CH7` to Return.
9. Assign `CH8` to kill.
10. Verify every displayed switch state before permitting arming.

The exact PX4 mode selection should be chosen during operator training. The initial
three-position proposal is:

| `SA` position | Proposed PX4 mode |
|---|---|
| up | Stabilized |
| middle | Altitude |
| down | Position |

Do not assign Return until position estimation, GNSS, Return altitude, home-position
behaviour, and the intended test site have been reviewed. Do not assign or test motor kill
with propellers installed.

## 12. Propeller-free acceptance test

The transmitter model is accepted only after all of the following pass:

- [ ] The active model name is `X500-PX4-01`.
- [ ] Internal RF uses CRSF and external RF is off.
- [ ] The receiver number is unique and recorded.
- [ ] `CH1–CH4` each respond to exactly one intended stick axis.
- [ ] Low throttle produces approximately `-100%`.
- [ ] Centered roll, pitch, and yaw are approximately zero.
- [ ] `CH5–CH8` each respond to exactly one intended switch.
- [ ] There are no unexpected mixes, curves, subtrims, delays, or extended limits.
- [ ] Startup warns for high throttle, Armed, Return, and Kill positions.
- [ ] The ExpressLRS firmware, target, EU domain, RF mode, packet rate, and power are recorded.
- [ ] The XR4 reconnects after a power cycle with both antennas installed.
- [ ] All sticks and switches appear correctly in QGroundControl.
- [ ] Transmitter power-off produces PX4 RC loss rather than held channel values.
- [ ] Arm, Return, and Kill meanings have been verified in QGroundControl with no propellers.
- [ ] Model Match, if enabled, accepts only the intended transmitter model/receiver number.

Record the final channel map and any deviations in the build record in
[`06_Setup.md`](06_Setup.md).

## Troubleshooting

### `CRSF` is missing under Internal RF

Confirm that the exact TX16S MK3 EdgeTX target was installed and inspect **Radio Settings →
Hardware → Internal RF Type**. Stop before changing serial or module settings if the displayed
hardware does not match the transmitter's documentation.

### ExpressLRS Lua script stays on `Loading`

Confirm that Internal RF is enabled for the current model, its mode is `CRSF`, and the Lua
script matches the installed ExpressLRS major version. Reboot the transmitter after firmware
or SD-card changes.

### A switch does not move a channel

Open **Mixes** and verify the switch is the line's **Source**, not merely its optional
activation condition. Then inspect the same channel in Channel Monitor.

### Two controls move the same channel

The channel probably has multiple mix lines. Remove the unintended mix so the baseline has
exactly one line per channel.

### Stick centers are substantially away from zero

Re-run the TX16S hardware calibration. Move gimbals horizontally and vertically using normal
pressure; do not force the endpoints and do not calibrate by moving in circles. Leave output
subtrim at zero.

### QGroundControl shows a reversed axis

Invert the corresponding channel in EdgeTX **Outputs**, verify it in Channel Monitor, and
repeat QGroundControl Radio Setup. Never reverse throttle without confirming that physical
low throttle still produces the low endpoint expected by PX4.

## References

- [EdgeTX color-radio user interface](https://manual.edgetx.org/color-radios/user-interface)
- [EdgeTX Inputs, Mixes, and Outputs](https://manual.edgetx.org/color-radios/model-settings/inputs-mixes-and-outputs)
- [EdgeTX Internal/External RF](https://manual.edgetx.org/v2.10/color-radios/model-settings/model-setup/internal-external-rf)
- [EdgeTX Channel Monitor](https://manual.edgetx.org/v2.10/color-radios/channel-monitor)
- [EdgeTX Preflight Checks](https://manual.edgetx.org/v2.8/edgetx-user-manual/user-manual-for-color-screen-radios/model-settings/model-setup/preflight-checks)
- [ExpressLRS Lua script](https://www.expresslrs.org/quick-start/transmitters/lua-howto/)
- [ExpressLRS switch channel modes](https://www.expresslrs.org/software/switch-config/)
- [ExpressLRS firmware regulatory options](https://www.expresslrs.org/quick-start/firmware-options/)
- [PX4 radio-control setup](https://docs.px4.io/main/en/config/radio)
- [PX4 Stabilized mode](https://docs.px4.io/main/en/flight_modes_mc/manual_stabilized)
- [PX4 Altitude mode](https://docs.px4.io/main/en/flight_modes_mc/altitude)
- [PX4 Position mode](https://docs.px4.io/main/en/flight_modes_mc/position)
- [PX4 ExpressLRS/CRSF connection guidance](https://docs.px4.io/main/en/getting_started/rc_transmitter_receiver)
- [Project hardware setup and acceptance guide](06_Setup.md)
