# Hardware Setup and Initial Test Guide

This guide brings the project's first aircraft from boxed hardware to a documented,
manually controllable PX4 platform. It deliberately stops before installing or running
the project's ROS 2 autonomy stack.

The build described here is the stack recorded in
[`04_Hardware.md`](04_Hardware.md):

- Holybro X500 v2 development kit
- Pixhawk 6X, Holybro M10 GNSS/compass, and 433 MHz SiK V3 radio pair
- RadioMaster TX16S MK3 and XR4 Gemini Xrossband ExpressLRS receiver
- GNB 4S 5500 mAh LiPo and ISDT K1 charger
- Raspberry Pi 5 (8 GB), 128 GB High Endurance microSD, and Holybro 5 A UBEC

Use the serial numbers, labels, and manuals supplied with the actual parts whenever they
differ from this guide. Holybro has sold several X500 v2/Pixhawk/power-module variants.
For PX4 buzzer and ESC/motor sound diagnosis, see the
[troubleshooting guide](08_Troubleshooting.md).

## Definition of done

The hardware is ready for later software integration when all of the following are true:

- the frame is rigid, wiring is restrained, and motor/propeller geometry is documented;
- the Pixhawk runs a recorded stable PX4 release and writes a retrievable `.ulg` log;
- sensor orientation, accelerometer, compass, level horizon, RC, flight modes, power
  sensing, actuators, and conservative failsafes have been configured and tested;
- every motor has been identified and tested **without propellers**;
- RC loss and ground-station link loss have been observed safely on the bench;
- the 5500 mAh battery fits, is restrained, and produces an acceptable center of gravity;
- the Raspberry Pi and UBEC have separately passed power, thermal, and shutdown tests;
- the Pi-to-laptop field-network path has passed SSH, transfer, load, reboot, and power-cycle
  tests, and the lawful SiK link has passed its QGroundControl test if it will be used;
- the aircraft's mass, configuration, firmware, parameters, and test results are recorded;
- any outdoor hover is conducted in accordance with the requirements in
  [`05_Governance.md`](05_Governance.md).

## Non-negotiable safety rules

1. Keep all propellers in a separate bag until the dedicated propeller-installation step.
2. Treat an installed propeller as live whenever a battery is connected. Never work over
   or reach through the propeller disc.
3. Disconnect all power before moving connectors. USB can also power the Pixhawk.
4. Charge lithium batteries on a non-flammable surface, in a fire-resistant charging
   container, with the balance lead connected, and while attended.
5. Stop using a battery that is swollen, punctured, hot at rest, mechanically damaged, or
   has an abnormal cell voltage. Do not improvise repairs to a LiPo pack.
6. Check connector polarity with a multimeter; do not trust wire colour or connector keying.
7. Never power a radio transmitter without its specified antenna(s) attached.
8. Do not bypass an arming check to make a warning disappear. Find and correct its cause.
9. Do not perform a first hover alone. Use an observer and a clear abort call.

The [RadioMaster TX16S MK3 manual](https://radiomasterrc.com/pages/user-manuals)
also requires propellers to be removed for maintenance. PX4's
[multicopter assembly overview](https://docs.px4.io/main/en/assembly/assembly_mc)
recommends removing power before connecting peripherals.

## Regulatory references and configuration assumptions

### Outdoor-operation records

The applicable theory and project classification analysis are maintained in
[`05_Governance.md`](05_Governance.md). This setup guide assumes that the operator determines
the applicable operating category there and records:

1. valid class/legacy evidence supporting Open/A3 or the applicable specific-category
   authorisation;
2. the operator e-ID, aircraft marking, insurance, pilot qualification, and any authorisation
   conditions required by that route; and
3. approval of the complete normal and contingency flight volume against the current dipul
   map, airspace/temporary restrictions, site permissions, and the regulatory note.

### Optional 433 MHz SiK telemetry

When the SiK link is included, record its exact model, frequency range, configured
hopping/channel behaviour, antenna gain, RF power, bandwidth, duty cycle, and conformity
evidence against the RF rules summarized in [`05_Governance.md`](05_Governance.md).

The initial workflow uses a direct USB cable between Pixhawk and QGroundControl, so the SiK
link may be omitted. For a SiK-equipped build, use the
[Holybro SiK documentation](https://docs.holybro.com/radio/sik-telemetry-radio-v3) and
[PX4 SiK setup](https://docs.px4.io/main/en/telemetry/sik_radio) for the technical setup.

The conditional SiK test below supplies the project's conservative profile. Because
configuration itself can cause transmission, its configuration method must be compatible
with the conditions documented in `05_Governance.md`.

### RF implementation baseline for the other links

Apply the RF theory in
[`05_Governance.md`](05_Governance.md). For implementation, use
only the antennas covered by the exact product's EU Declaration of Conformity and do not
substitute an undocumented antenna.

| Link | Initial German configuration | Do not use |
|---|---|---|
| TX16S MK3 ↔ XR4 ExpressLRS | Verified LBT/EU hardware; `EU_CE_2400` for 2.4 GHz and, only if 868 MHz is enabled, `EU_868`; 10 mW TX maximum and explicit 10 mW receiver telemetry power with covered stock antennas | FCC regulatory domain, higher-power unlock, `MatchTX` telemetry power during acceptance, or an undocumented antenna |
| Pi ↔ laptop Wi-Fi | Regulatory country `DE`; prefer 2.4 GHz; if the Pi operates while installed on the UAS at 5 GHz, use only channels 36, 40, 44, or 48 | On-UAS 5 GHz channels 52–64 or 100–140; country `00`, a foreign country, or a driver/firmware regulatory override |
| SiK telemetry | Conditional profile in Stage 8 with documented RF parameters | Factory 100 mW operation or configuration by trial and error on air |

Selecting an EU firmware domain does not replace the exact hardware/antenna conformity
check. Verify the physical SKU/label and matching documents from the
[RadioMaster certification page](https://radiomasterrc.com/pages/certificatiion). The values
above are conservative project settings, not a declaration that a device is compliant.

### Companion-computer installation

The purchased parts do not yet define a safe, complete Raspberry Pi installation. Before
mounting the Pi, select and document:

- an active cooler compatible with the X500 mounting arrangement;
- an insulated enclosure or board protection that preserves airflow;
- a fused, mechanically retained UBEC input harness connected in parallel with the aircraft
  supply at an appropriate distribution point;
- a short, 5 A-capable UBEC-to-Pi power harness and whether it enters through USB-C or the
  5 V GPIO pins;
- a Pixhawk `TELEM2` interface harness, or a supported Ethernet/USB-serial alternative;
- a method for commanding and verifying clean Linux shutdown before flight-battery removal.

Do not feed the Pi from a Pixhawk telemetry-port 5 V pin. PX4 explicitly requires companion
computers to have a separate supply.

## Required tools and consumables

Have these available before assembly:

- the tools supplied with the X500 kit and correctly sized metric hex drivers;
- small torque-aware hand tools (do not use an impact driver);
- digital multimeter with continuity and DC-voltage ranges;
- current-limited bench supply or a correctly rated smoke stopper for first logic-only
  battery power-up;
- threadlocker suitable for metal-to-metal fasteners, if Holybro specifies it;
- cable ties, braided sleeve, and adhesive tie mounts;
- heat-shrink, proper crimping/soldering equipment, and strain relief for any custom harness;
- non-conductive work surface, eye protection, LiPo charging bag/container, and fire plan;
- scale, ruler/calipers, paint marker, and a notebook or the build record below;
- laptop with a data-capable USB cable and current stable
  [QGroundControl](https://docs.qgroundcontrol.com/master/en/qgc-user-guide/getting_started/download_and_install.html).

A smoke stopper is only for low-current logic bring-up. Bypass/remove it before motor tests;
never try to spin four motors through a small smoke stopper.

## Port and power plan

Label both ends of every lead before closing the frame.

| Source | Destination | Purpose | Notes |
|---|---|---|---|
| Flight battery XT60 | power-module battery input | aircraft power | Verify XT60 polarity first |
| Power-module output | X500 PDB input | motor/auxiliary distribution | Confirm the actual module's IN/OUT labels |
| Power-module signal lead | Pixhawk `POWER1` | regulated FC power and battery telemetry | Never force the connector |
| PDB XT30 outputs | four ESC power inputs | motor power | Match arm labels; leave service loops |
| ESC signal/GND leads | Pixhawk PWM output bank | motor commands | Use the X500 airframe mapping verified in QGC |
| M10 cable | Pixhawk `GPS1` | GNSS, compass, safety switch/buzzer/LED | Arrow forward, mast away from power wiring |
| Air SiK radio | Pixhawk `TELEM1` | optional later MAVLink GCS link | Omit for the initial USB workflow |
| XR4 CRSF | Pixhawk `TELEM3` | RC commands and CRSF telemetry | Cross TX/RX; reserve `TELEM2` for the Pi |
| UBEC input | fused aircraft supply branch | companion power | Do not connect during initial aircraft bring-up |
| UBEC 5.2 V output | Raspberry Pi power input | companion power | Custom, 5 A-rated harness required |
| Pixhawk `TELEM2` | Raspberry Pi UART/interface | later ROS 2 link | Signal/GND only; do not power Pi from this port |

For the XR4 on `TELEM3`, use the Pixhawk telemetry connector's documented pinout and verify
it against the actual Pixhawk 6X baseboard manual before crimping:

| Pixhawk telemetry signal | XR4 pad/lead |
|---|---|
| pin 1, `+5V` | `5V` |
| pin 2, Pixhawk `TX` | XR4 `RX` |
| pin 3, Pixhawk `RX` | XR4 `TX` |
| pin 6, `GND` | `GND`/`-` |

Leave CTS and RTS unconnected. The current XR4 manual specifies a 5.0–12.6 V input and a
CRSF interface, but verify the label/manual shipped with the receiver. Install both supplied
XR4 antennas before power, keep their active T elements clear of carbon and high-current
wiring, separate the two antennas, and avoid tight bends or loads on the IPEX connectors.

Useful wiring references:

- [Pixhawk 6X wiring quick start](https://docs.px4.io/main/en/assembly/quick_start_pixhawk6x)
- [PX4 RC/ExpressLRS connection guidance](https://docs.px4.io/main/en/getting_started/rc_transmitter_receiver)
- [PX4 CRSF telemetry configuration](https://docs.px4.io/main/en/telemetry/crsf_telemetry)
- [RadioMaster manuals, including XR4](https://radiomasterrc.com/pages/user-manuals)
- [PX4 Raspberry Pi companion wiring](https://docs.px4.io/main/en/companion_computer/pixhawk_rpi)

## Stage 0 — Inventory and establish a baseline

Do not assemble while discovering missing or mismatched parts.

- [ ] Photograph the kit contents, connector labels, motor numbers, arm markings, and
      Pixhawk/M10/SiK/XR4 labels.
- [ ] Record Pixhawk hardware revision and serial number; do not infer the sensor set from
      the name “6X.”
- [ ] Record the exact power-module model and its supported cell count.
- [ ] Confirm the flight battery is 4S, inspect it, confirm XT60, and measure connector
      polarity and each cell voltage before connecting it to anything.
- [ ] Confirm the charger, charge leads, balance connectors, and mains lead are undamaged.
- [ ] Inspect all carbon plates for cracks/delamination and all motor shafts/bells for play.
- [ ] Count fasteners against the
      [official X500 v2 frame assembly manual](https://docs.holybro.com/company/user-manuals/drone-dev-kit).
- [ ] Verify the Pixhawk microSD is the intended 32 GB SanDisk Extreme card. Back up anything
      present, format it as required by PX4, then insert it with aircraft power removed.
- [ ] Create the build record at the end of this document.

**Gate 0:** no unexplained damage, wrong connector, abnormal battery cell, or unidentified
power module remains.

## Stage 1 — Prepare the batteries

### TX16S battery

1. Inspect the RadioMaster 2S 5000 mAh Li-ion pack and both connectors.
2. Install it exactly as shown in the TX16S MK3 manual; do not pinch the lead under the cover.
3. Prefer the transmitter's supported internal USB-C balance charger for the first charge.
4. Charge attended on a non-flammable surface and verify that the displayed pack voltage is
   plausible for 2S Li-ion (never more than 8.4 V).
5. Set a conservative low-voltage alarm in EdgeTX according to the battery manual.

If using the K1 instead, select **Li-ion, 2S**, attach both main and balance connections with
the proper lead, and do not exceed the pack manufacturer's 2 A maximum. Never use the 4S
LiPo program for this battery.

### Flight battery

1. Read and follow the labels supplied with the GNB pack and the
   [ISDT K1 manual](https://www.isdt.co/down/pdf/K1.pdf).
2. Confirm all four cell voltages are close to one another. Quarantine the pack if a cell is
   abnormal or the charger reports a cell-count/voltage mismatch.
3. Select **LiPo balance charge, 4S**. For the first charge, use a conservative current no
   greater than 0.5C (2.75 A for 5500 mAh), unless the battery label requires less.
4. Confirm the charger detects 4S before starting. Remain present and periodically check for
   heat, swelling, smell, or cell divergence.
5. Confirm the final per-cell values are balanced and at or below 4.20 V/cell.
6. Use the charger's LiPo storage program (about 3.8 V/cell) when the pack will not be used
   soon. Do not store it fully charged or depleted.

**Gate 1:** both packs charge normally, remain cool and undamaged, and have balanced cells.

## Stage 2 — Assemble the X500 v2 frame

Follow the pictures, fastener callouts, and arm numbering in Holybro's
[X500 v2 frame assembly manual](https://docs.holybro.com/company/user-manuals/drone-dev-kit).
This section defines the order and inspection points rather than reproducing the manual.

1. Assemble the payload and battery holders on the two rails. Seat rubber hanger rings with
   fingers or a blunt plastic tool; sharp tools can tear them.
2. Fit the lower plate standoffs, power-distribution board, and rail hangers.
3. Assemble and attach both landing-gear structures. Verify equal height and no rocking.
4. Dry-route the four ESC power leads, power-module leads, and motor-signal leads now; access
   becomes worse after the top plate is installed.
5. Insert all four labelled arms in their marked positions. Start all long arm fasteners and
   locknuts loosely before tightening any one arm.
6. Square the arms, confirm the motor shafts are vertical, then tighten the arm fasteners in
   a cross pattern. Do not crush carbon or nylon fittings.
7. Mount the GNSS mast/base but leave the M10 removable until routing is final.
8. Leave the Pi plate empty for now. Its cooler, enclosure, power harness, and communication
   harness are unresolved.

Use threadlocker only where compatible and only on metal-to-metal threads. Keep it away from
nylon/plastic and bearings. Do not invent torque values: use Holybro's value if supplied;
otherwise tighten evenly with hand tools and add witness marks for inspection.

**Gate 2:** the frame sits level, all arms are fully seated and correctly numbered, no cable
is pinched, and every structural fastener has been independently checked and witness-marked.

## Stage 3 — Build and inspect the unpowered power system

1. Keep the battery and all electronics disconnected.
2. Connect the four ESC XT30 power leads to the PDB and secure each lead away from sharp
   carbon edges and motor bells.
3. Connect the power-module output to the PDB and leave its battery input disconnected.
4. With the multimeter in continuity/resistance mode, verify:
   - battery positive is not shorted to battery negative;
   - battery positive reaches every ESC positive;
   - battery negative reaches every ESC negative;
   - frame/carbon is not unintentionally connected to positive;
   - all connector polarities agree with the flight battery.
5. Route signal wiring separately from battery/ESC wiring where practical. Leave enough
   service loop for vibration isolation, but nothing that can enter a propeller disc.
6. Secure the power module and PDB so their solder joints and connectors do not carry loads.

Do not connect the UBEC at this stage. Its branch harness must be fused, insulated, and
strain-relieved before joining the aircraft distribution.

**Gate 3:** polarity and continuity measurements are recorded and there is no unexplained
low-resistance path across the battery input.

## Stage 4 — Mount the Pixhawk and low-power peripherals

1. Mark the aircraft nose clearly.
2. Mount the Pixhawk close to the geometric/expected center of gravity, top side up, with its
   arrow pointing forward. Use the supplied vibration-isolating mount/tape; do not bridge it
   with tight cable ties.
3. Mount the M10 on its mast with its arrow forward and maximum practical separation from
   motors, ESCs, PDB, battery, UBEC, and high-current leads.
4. With all power removed, connect M10 to `GPS1` and the power-module signal lead to
   `POWER1`.
5. Connect ESC signal and ground wires to the Pixhawk output bank used by the Holybro X500
   airframe definition. Do not rely on position alone; record output-to-arm mapping and
   verify it later using QGroundControl's actuator identification.
6. Mount the XR4 on an insulated pad and connect the custom CRSF harness to `TELEM3` as in the
   port plan. Route both antenna T elements away from carbon and power wiring.
7. Leave `TELEM1` empty for the initial USB workflow. Leave `TELEM2` capped and reserved for
   the Pi.
8. Inspect every Pixhawk plug with a light: correct port, fully seated, no bent contact, no
   tension, and no connector inserted off by one pin.

The Pixhawk 6X labels `I/O PWM OUT` as PX4 `MAIN` and `FMU PWM OUT` as PX4 `AUX`.
The X500 airframe preset has historically used the FMU/AUX bank, but the actual PX4/QGC
actuator assignment is authoritative. Never assume “output 1” means a particular physical
corner.

**Gate 4:** arrows point forward, the controller remains vibration-isolated, the GPS is
separated from high-current wiring, and the as-built port map is recorded.

## Stage 5 — First Pixhawk power-up over USB only

1. Remove the flight battery from the bench. Confirm again that no propellers are installed.
2. Connect the Pixhawk directly to the laptop by a known data-capable USB cable.
3. Start QGroundControl and confirm it identifies the board as Pixhawk 6X/FMUv6X.
4. Record current firmware and parameters before changing anything. Save a parameter backup
   if QGroundControl offers one.
5. Check the vehicle messages and sensor list for missing IMUs, barometers, compass, SD card,
   or repeated reboot/brownout errors.
6. Reboot once and verify a new `.ulg` log is written to the microSD and can be downloaded.

**Gate 5:** stable USB connection, correct board identity, healthy sensors, detected SD card,
and a retrievable boot log.

## Stage 6 — Install a clean PX4 baseline

Use QGroundControl's
[standard configuration sequence](https://docs.px4.io/main/en/config/).

1. Choose a released **stable** PX4 build supported by Pixhawk 6X and M10. Prefer the stable
   release used by the Month 1 simulation if it is still supported; do not put a `main`,
   nightly, beta, or custom build on the aircraft for this baseline.
2. Record the exact PX4 version and firmware hash, then flash it through QGroundControl.
3. Select `Quadrotor X > Holybro X500 V2` (wording can vary slightly by QGC/PX4 version).
4. Reboot when requested and export a fresh parameter file named with date, aircraft ID, and
   PX4 version.
5. Confirm the actuator geometry shows four motors in the same physical X arrangement as the
   frame. Do not run motors yet.

Do not copy all SITL parameters onto the aircraft. Airframe, sensors, power module, actuator
outputs, and failsafes must come from the real vehicle configuration.

**Gate 6:** stable firmware and X500 v2 airframe are recorded; no custom autonomy code is on
the Pixhawk.

## Stage 7 — Configure and bind the RC system

### Configure the TX16S

1. Create a new, dedicated EdgeTX model; do not reuse a model that can bind another aircraft.
2. Use the internal ExpressLRS module. Start at a conservative packet rate and legal RF power.
3. Assign at least:
   - four primary stick axes;
   - arm/disarm switch;
   - mode switch with Manual/Stabilized, Altitude, and Position (or the modes selected during
     training);
   - Return switch;
   - kill switch, protected against accidental activation.
4. Add spoken alerts for armed state, mode changes, telemetry loss, and transmitter battery.
5. Verify throttle is low and arm/kill switches are safe before enabling RF.

### Verify ExpressLRS firmware and bind

1. Fit both XR4 antennas before powering the receiver.
2. Check the TX16S product label, sales SKU, CE marking, instructions, and EU Declaration of
   Conformity. RadioMaster lists distinct FCC and LBT variants; the LBT black SKU is currently
   shown as `RM0157.0120-BLK-LBT-A`. Check rather than inferring the variant from firmware.
   Do the equivalent check for the XR4 using RadioMaster's XR-series certification document.
   If either exact device is FCC-only or the identity does not match the EU documentation,
   stop and obtain the correct variant or written manufacturer confirmation. Reflashing an
   FCC device does not by itself establish conformity under the EU Radio Equipment Directive.
3. In the ExpressLRS Lua script or each device's Web UI, record the hardware name, firmware
   version, commit, radio chip, regulatory domain, and binding UID. Use the
   [ExpressLRS Web UI guide](https://www.expresslrs.org/quick-start/webui/) to locate these
   fields. Do not expose the binding phrase in the build log.
4. Update the internal module and XR4 to the same compatible official ExpressLRS release,
   selecting the exact device-reported targets. Build/flash with `EU_CE_2400` for 2.4 GHz and
   `EU_868` for 868 MHz when that band is enabled on the dual-band target. Both ends must show
   matching EU domains. Follow the official
   [firmware-options guide](https://www.expresslrs.org/quick-start/firmware-options/),
   [transmitter update guide](https://www.expresslrs.org/quick-start/transmitters/updating/),
   and [receiver update guide](https://www.expresslrs.org/quick-start/receivers/updating/).
   If the Configurator does not offer the correct EU combination for the exact target, stop;
   do not substitute an FCC/ISM domain.
5. Set a unique binding phrase. In the Lua script, open `TX Power`, set `Max Power` to
   **10 mW**, and leave higher-power unlocking disabled. Dynamic power may be enabled only
   after confirming that its maximum remains 10 mW. Under `Tlm Power`, set the XR4 telemetry
   power explicitly to **10 mW**. Do not use `MatchTX` during acceptance: ExpressLRS documents
   that a receiver in that mode normally boots at its default, usually maximum, power until
   it receives a power update. See the official
   [ExpressLRS Lua settings guide](https://www.expresslrs.org/quick-start/transmitters/lua-howto/).
6. For the initial link, select `RF Band: 2.4GHz`, `Packet Rate: 150Hz`,
   `Switch Mode: Hybrid`, `Telem Ratio: Std`, and `Link Mode: Normal` if that item is shown.
   `X-Band` is simultaneous sub-GHz plus 2.4 GHz GemX, while `900MHz` is sub-GHz only;
   neither is the initial profile. ExpressLRS `3.4.0` is a firmware version, not a 3.4 GHz
   band. The XR4 follows the compatible TX band after synchronization; configure its
   telemetry power under `Other Devices` rather than looking for a separate receiver band
   switch. If the documented dual-band/GemX mode is later required, enable it only after both
   `EU_CE_2400` and `EU_868` are verified and the 10 mW limits above survive a receiver and
   transmitter power cycle. The Lua band menu does not set the firmware regulatory domain.
7. Bind, power-cycle both ends, reopen the Lua script/Web UI, and verify that the firmware,
   domains, band/mode, TX maximum, and receiver telemetry power persisted. Confirm a stable
   link and record packet rate and telemetry ratio as well.

### Enable CRSF on the Pixhawk

1. In QGroundControl parameters, set `RC_CRSF_PRT_CFG` to `TELEM3`.
2. Enable `RC_CRSF_TEL_EN` if bidirectional CRSF telemetry is wanted.
3. Ensure no MAVLink/GPS instance is also assigned to `TELEM3`; unmap the conflicting
   function if present. Reboot after changing the port assignment, before radio calibration.
   Use PX4's
   [serial-port configuration guide](https://docs.px4.io/main/en/peripherals/serial_configuration)
   rather than assigning two functions to the same UART.
4. Run QGroundControl Radio Setup. Verify channel direction, endpoints, centers, deadband,
   and every switch. Correct channel direction in EdgeTX rather than accepting a backwards
   control.
5. Verify QGroundControl receives no RC input when the transmitter is turned off; “hold last
   value” is not an acceptable receiver failsafe.
6. In **Vehicle Setup → Flight Modes** (and switch assignments), map the intended mode,
   arm, Return, and kill channels. For the project's dedicated eight-channel TX16S model,
   verify `RC_MAP_FLTMODE=6`, `RC_MAP_ARM_SW=5`, `RC_MAP_RETURN_SW=7`, and
   `RC_MAP_KILL_SW=8` in **Parameters** after using the UI. Confirm the actual channel
   monitor and every physical switch position before accepting these values; if the
   transmitter model differs, map the channels observed in QGroundControl instead.

The dedicated model in [`07_FlightModel.md`](07_FlightModel.md) puts arm on `CH5` and the
three-position flight mode on `CH6`. ExpressLRS Hybrid/Wide transmits `CH5` as a two-position
arm channel; a three-position mode switch on `CH5` cannot work as intended over this link.

Keep the kill switch disarmed/inactive throughout setup. PX4's
[radio-control setup](https://docs.px4.io/main/en/config/radio) and
[CRSF guide](https://docs.px4.io/main/en/telemetry/crsf_telemetry) are authoritative if the
parameter names or UI differ in the installed stable release.

**Gate 7:** correct stick movement, assigned modes, and switch states are visible in QGC;
CRSF telemetry is stable, exact LBT/EU hardware evidence and post-power-cycle EU settings
are recorded, and transmitter-off produces RC loss.

## Stage 8 — First battery power, still without propellers

1. Remove USB power. Secure the aircraft so it cannot fall or rotate.
2. Confirm the Pi, UBEC, and SiK radio are disconnected; this first test powers only the core
   aircraft and XR4.
3. Set all transmitter switches safe, throttle low, then turn on the transmitter.
4. Put the current-limited source/smoke stopper in series with the battery for a logic-only
   check. Connect the battery while ready to disconnect immediately.
5. Watch, listen, and smell. Disconnect at once for excessive current, hot wiring, smoke,
   repeated boot tones, or abnormal ESC tones.
6. Confirm the Pixhawk, M10, and XR4 start; connect QGroundControl over USB only after the
   battery-powered system is stable.
7. Compare QGroundControl battery voltage with a calibrated multimeter at the power-module
   input. It should be close; a large error indicates wrong module/configuration or wiring.
8. Power down, inspect connector temperature and wiring, and remove the smoke stopper before
   actuator testing.

**Gate 8:** normal boot and current draw, no heating or smell, and plausible battery voltage.

### Conditional SiK-to-ground-station acceptance test

This optional test does not depend on the ROS 2 autonomy stack. Run it when the build includes
the SiK link; otherwise continue using the direct Pixhawk USB connection.

1. Record the exact air- and ground-radio models, CE markings, firmware versions, antenna
   part numbers/gain, and the matching EU Declaration of Conformity for the exact 433 MHz
   units and supplied antennas.
2. Before applying power to **either** SiK radio, fit its correct antenna. Configure both
   radios with Mission Planner's `Initial Setup` → `Optional Hardware` →
   `SiK Radio` page using the configuration method assessed under `05_Governance.md`. Select
   the ground radio's COM port, select 57600 baud, leave Mission Planner's main vehicle
   connection disconnected, and choose `Load Settings`. Use this conservative German profile
   on **both** ends:

   | SiK setting | Value |
   |---|---:|
   | `MIN_FREQ` | `433050` kHz |
   | `MAX_FREQ` | `434790` kHz |
   | `TXPOWER` | `5` (5 dBm, approximately 3.2 mW conducted) |
   | `DUTY_CYCLE` | `10` (%) |
   | `NUM_CHANNELS` | greater than `1`, identical at both ends |
   | `NETID` | a non-default project-specific value, identical at both ends |

   Retain the factory `AIR_SPEED`, `ECC`, `MAVLINK`, `LBT_RSSI`, and `MAX_WINDOW` initially,
   but confirm every setting that the SiK firmware requires to match is identical. Do not
   treat LBT as a substitute for the 10% duty-cycle limit. Select `Copy Required Items to
   Remote`, save the settings, reload them, and verify the stored local and remote values.
   ArduPilot's official documentation provides the
   [Mission Planner procedure and power-value mapping](https://ardupilot.org/copter/docs/common-configuring-a-telemetry-radio-using-mission-planner.html),
   the [SiK parameters that must match](https://ardupilot.org/copter/docs/common-3dr-radio-advanced-configuration-and-technical-information.html),
   and the same conservative
   [European frequency/power/duty profile](https://ardupilot.org/copter/docs/common-telemetry-radio-regional-regulations.html).
3. Before switching away from the direct Pixhawk USB connection, open **QGroundControl →
   Vehicle Setup → Parameters** and verify the Pixhawk's SiK/GCS MAVLink instance. PX4 normally
   supplies these `TELEM1` defaults; change only a value that differs, then reboot and verify
   the saved values. Match the 57600 baud setting to both SiK radios:

   | PX4 parameter | Required check for this build |
   |---|---|
   | `MAV_0_CONFIG` | `TELEM 1` (not `TELEM2`/`TELEM3`) |
   | `SER_TEL1_BAUD` | `57600` |
   | `MAV_0_MODE` | `Normal` GCS stream profile |
   | `MAV_0_RATE` | keep the installed stable PX4 default initially; record its value |
   | `MAV_0_RADIO_CTL` | enabled, if the radio reports `RADIO_STATUS` |
   | `MAV_0_FLOW_CTRL` | auto-detected initially; do not force on without a wired RTS/CTS path |

   Ensure no other service is assigned to `TELEM1`. These are **Pixhawk** parameters, not
   SiK RF settings; QGroundControl cannot establish the radios' frequency, RF power, duty
   cycle, or conformity. See [PX4 serial-port configuration](https://docs.px4.io/main/en/peripherals/serial_configuration).
4. With all power removed and propellers still absent, mount the air radio and restrain its
   antenna and cable away from the XR4 antennas,
   GNSS/compass, carbon frame, and high-current wiring.
5. Connect the air radio to Pixhawk `TELEM1`. Connect the ground radio directly to the laptop
   by USB. Do not use an unpowered USB hub.
6. Close any QGroundControl connection to the Pixhawk's direct USB port, then disconnect that
   cable. This ensures the next result actually uses the SiK path.
7. In **QGroundControl → Application Settings → Comm Links**, ensure SiK Radio auto-connect
   is enabled. Turn on the RC transmitter and battery-power the propeller-free aircraft.
   Confirm the ground radio appears as a serial device and QGroundControl connects. If it
   does not auto-connect, add a manual **Serial** Comm Link for that device at **57600 baud**
   (leave high-latency mode off initially). Do not keep both auto-connect and a manual link
   competing for the same device. If connection still fails, inspect the radio and QGC logs
   before changing settings; do not randomly change baud rate, firmware, or one end of the
   radio pair. See [QGC Comm Links](https://docs.qgroundcontrol.com/master/en/qgc-user-guide/settings_view/comm_links.html).
8. Verify the correct vehicle identity and that heartbeat, attitude, GNSS, battery, RC, and
   vehicle-status values continue to update. Read a known parameter and confirm a parameter
   refresh completes without disconnecting.
9. Observe the available local/remote RSSI, noise, error-correction, receive-error, and packet
   loss/link-drop indicators for at least 10 minutes. Record the test distance, antenna
   orientation, values, disconnects, and any QGroundControl warnings.
10. Test both startup orders: aircraft then ground radio, and ground radio then aircraft. In
   each case QGroundControl must reconnect without editing settings.
11. Defer the intentional data-link-loss test until Stage 11, after its PX4 timeout and action
    have been configured. Do not assume a factory failsafe setting is bench-safe.
12. Shut down by disconnecting the flight battery first, then the ground radio. Inspect both
    radios, their connectors, and the air-radio cable for abnormal heat or looseness.

**SiK gate:** a stable 10-minute MAVLink/QGroundControl session, correct parameter and live
telemetry exchange, and automatic reconnection in either startup order. Complete the separate
data-link-loss/failsafe gate in Stage 11 before treating the link as flight-ready. This bench
test does not replace a lawful outdoor range test.

## Stage 9 — Calibrate sensors and battery sensing

Work through QGroundControl Vehicle Setup in this order:

1. **Orientation:** confirm the animated vehicle moves exactly like the real frame. Correct
   the configured board rotation if it does not.
2. **Gyroscope:** calibrate on a rigid, vibration-free surface.
3. **Accelerometer:** follow all requested orientations and keep the vehicle still at each.
4. **Compass:** perform outside and away from reinforced concrete, vehicles, speakers,
   laptops, phones, batteries, power tools, and ferrous objects. Keep the final flight wiring
   and GPS mast configuration in place.
5. **Level horizon:** use a truly level surface and the aircraft's normal landing gear.
6. **Battery:** select/configure the actual power module. Compare reported voltage and
   current with trusted instruments; calibrate only from measurements, not expected values.
   In **Vehicle Setup → Power**, check `BAT1_SOURCE`, `BAT1_N_CELLS` (4S), and
   `BAT1_CAPACITY` against the installed module and pack. Record the measured voltage/current
   scaling and any corresponding `BAT1_*` values changed by QGroundControl. Do not copy
   calibration coefficients from another power-module variant.

The selected 5500 mAh pack is outside Holybro's published 2000–5000 mAh reference range.
Enter the actual capacity but treat remaining percentage as an estimate until current-sensor
calibration and measured discharge data exist. Use voltage and conservative time limits for
the first flights.

After calibration, reboot and repeat the orientation sanity check. Export the parameter set.

**Gate 9:** all sensor calibrations pass, displayed attitude follows reality, compass is free
of obvious interference, and battery voltage agrees with the meter.

## Stage 10 — Identify, map, and test motors

**Propellers must still be removed. Wear eye protection.**

1. Mark physical corners on the frame (for example FL, FR, RR, RL) without assuming PX4
   motor numbers.
2. In QGroundControl Actuators, use the identify/test function at the minimum useful level to
   pulse one output at a time.
3. For each output, record which physical motor moves. If the wrong corner moves, change the
   actuator function assignment or connector mapping in **Actuator Outputs**; do not
   compensate mentally. Record the final `Motor 1`–`Motor 4` function-to-physical-output
   map. The underlying `PWM_*_FUNC*` parameter names depend on the selected output bank, so
   use QGroundControl's displayed mapping rather than copying numeric assignments blindly.
4. Verify each motor's required direction against QGroundControl's displayed X500 geometry.
   If direction is wrong, disconnect the battery and correct it by the ESC-supported method
   (for a conventional three-phase motor, usually swap any two phase wires). Do not alter
   direction while powered.
5. Listen for scraping, bearing noise, hesitation, or a motor/ESC that starts significantly
   later than the others. Stop and diagnose any difference.
6. If the installed BLHeli S ESC/input protocol requires throttle-range calibration, use
   QGroundControl's documented ESC calibration with propellers removed. Do not calibrate
   DShot ESCs; DShot does not use throttle endpoints.
7. Repeat the one-at-a-time identification after any output, wiring, firmware, or airframe
   change.

Follow PX4's current
[actuator configuration and testing guide](https://docs.px4.io/main/en/config/actuators).

**Gate 10:** all four output-to-corner mappings and rotations match the on-screen geometry,
motors start smoothly, and the result is recorded.

## Stage 11 — Configure and bench-test failsafes

Start from PX4's
[safety/failsafe guide](https://docs.px4.io/main/en/config/safety); do not blindly copy
values from SITL.

1. Assign an intentional arm switch and verify disarm.
2. Configure the protected kill switch and test its indication **without propellers**.
3. In **Vehicle Setup → Safety**, set and record RC-loss timeout `COM_RC_LOSS_T` and action
   `NAV_RCL_ACT`; review any mode exceptions (`COM_RCL_EXCEPT`) and recovery behaviour. For
   bench testing, a Land or Disarm action is easier to verify safely than Return; choose
   final in-flight behaviour only after understanding mode/position requirements.
4. Configure ground-station data-link loss separately: set and record `COM_DL_LOSS_T` and
   `NAV_DLL_ACT`, and review `COM_DLL_EXCEPT`. If SiK is fitted, use its QGroundControl link
   for the loss test, not the direct Pixhawk USB connection. If SiK is omitted, use the
   actual intended GCS path. Test the action in step 8 after all failsafes are configured.
5. Configure conservative battery warning, critical, and emergency thresholds
   (`BAT_LOW_THR`, `BAT_CRIT_THR`, `BAT_EMERGEN_THR`) and the low-battery action
   (`COM_LOW_BAT_ACT`) in **Vehicle Setup → Safety**. Do not enable
   flight termination merely because it appears in a generic example; an aircraft without a
   recovery device will fall immediately.
6. In **Vehicle Setup → Safety → Return**, review `RTL_RETURN_ALT` and the related Return
   behaviour (`RTL_DESCEND_ALT`, `RTL_LAND_DELAY`, and the multicopter cone settings).
   Set a site-appropriate return height only after surveying the intended test site and
   understanding PX4 Return mode; do not copy the simulator's altitude.
7. In **Vehicle Setup → Safety → Geofence**, set an initial geofence appropriate to the
   eventual approved test area. Record `GF_MAX_HOR_DIST`, `GF_MAX_VER_DIST`, and `GF_ACTION`;
   review the breach action deliberately and do not choose Terminate by default.
8. With props removed, arm only if all checks pass and the aircraft is restrained. Verify:
   - RC off causes the configured RC-loss event/action;
   - disconnecting **only the ground radio** from the laptop (or the actual intended GCS
     path if SiK is omitted) produces the configured data-link event/action after the
     timeout; reconnect and verify recovery;
   - kill switch stops outputs;
   - disarm stops outputs;
   - reconnect/recovery behaviour matches the plan.
9. Confirm every event in QGC and in the downloaded `.ulg` log.

PX4 provides a formal
[multicopter failsafe test card](https://docs.px4.io/main/en/test_cards/mc_04_failsafe_testing),
but its airborne actions are later flight tests, not permission to perform them during this
bench stage.

**Gate 11:** arming/disarming and loss events are deterministic, logged, and match the
written configuration.

## Stage 12 — Prepare and bench-test the Raspberry Pi separately

This stage prepares the companion without integrating the project's ROS 2 stack.

1. Fit the chosen Raspberry Pi 5 active cooler according to its instructions.
2. Flash the 128 GB High Endurance card with the project's base OS target (currently Ubuntu
   24.04 LTS 64-bit in `01_Brainstorming.md`). Set a unique hostname, non-default user,
   SSH key, locale/time zone, and network configuration. Do not install the autonomy stack.
3. Boot initially from an official/reputable 5 V, 5 A USB-C bench supply. Update the OS and
   Pi EEPROM, reboot, and confirm storage capacity, memory, network, and clean shutdown.
4. Exercise CPU, memory, storage, network, and expected USB peripherals for at least
   30 minutes while logging temperature and checking for thermal throttling, undervoltage,
   I/O errors, and resets.
5. Back up or image this clean baseline card.
6. With the UBEC disconnected from the Pi, inspect the solder bridge and set **5.2 V** using
   Holybro's diagram. Power the UBEC from a current-limited source spanning the expected 4S
   voltage range; verify polarity and voltage with no load and with a representative load.
7. Measure voltage at the far end of the final Pi cable under load. It must remain within the
   Pi input specification without unsafe overshoot, excessive ripple, connector heating, or
   undervoltage events.
8. Only after those measurements, power the Pi from the UBEC and repeat the 30-minute load
   test. Check the full input range, especially near full-charge 4S voltage (16.8 V) and the
   planned low-battery cutoff.
9. A non-PD UBEC does not advertise 5 A over USB-C. If the Pi limits peripheral power, follow
   Raspberry Pi's documented `PSU_MAX_CURRENT`/USB-current configuration only after proving
   that the UBEC and complete harness can safely provide 5 A. Never suppress an undervoltage
   warning without fixing the electrical cause.
10. Run `sudo shutdown -h now`, wait for shutdown to complete, and only then remove UBEC
    input power. Repeat several times and verify the filesystem remains clean.

### Pi-to-laptop network acceptance test

Run this first on the bench supply and repeat on UBEC power. Test every network interface that
is intended for field use; passing Ethernet does not establish that Wi-Fi also works.

1. Before enabling Wi-Fi, set the Pi's regulatory country to `DE`. On the planned Ubuntu
   24.04 image, add `regulatory-domain: DE` under the existing `wlan0` entry in its
   `/etc/netplan/*.yaml` configuration; do not replace the rest of the generated network
   configuration or expose its password in the build log. A minimal structural example is:

   ```yaml
   network:
     version: 2
     wifis:
       wlan0:
         regulatory-domain: DE
         access-points:
           "FIELD_SSID":
             band: 2.4GHz
   ```

   Work from a local console or retain Ethernet access, then run `sudo netplan generate`,
   `sudo netplan try`, and `sudo netplan apply`. Netplan documents the
   [`regulatory-domain`, `band`, and `channel` keys](https://netplan.readthedocs.io/en/latest/netplan-yaml/#properties-for-device-type-wifis).
   If using Raspberry Pi OS instead, use Raspberry Pi's documented
   `sudo raspi-config nonint do_wifi_country DE` command. Never select a false country to
   expose additional channels or power.
2. Prefer 2.4 GHz for the first aircraft link. If 5 GHz is necessary while the Pi is installed
   on the UAS, configure the access point for channel 36, 40, 44, or 48 and pin the Pi's
   matching Netplan access-point entry with `band: 5GHz` and the actual `channel:`. Do not
   allow automatic selection of channels 52–64 or 100–140. If the laptop or field router
   creates the network, set its country to Germany and pin the same permitted band/channel
   in its vendor-supported UI; do not use unofficial region overrides.
3. Apply/reboot, then use `iw reg get` to confirm `DE` and `iw dev wlan0 link` to record the
   actual frequency. Convert the reported frequency to a channel and check it against the
   rule above; a saved configuration alone is not proof of the active channel. Repeat after
   every OS image, Wi-Fi adapter, access-point, or antenna change. Raspberry Pi's official
   [wireless configuration documentation](https://www.raspberrypi.com/documentation/configuration/)
   explains why setting the correct country controls available channels and transmit power.
4. If Bluetooth is not required for commissioning, disable it before installed-aircraft
   testing with `sudo rfkill block bluetooth`, reboot, and verify its blocked state with
   `rfkill list`. If it is later required, use only the Pi's covered onboard radio/antenna
   and re-enable it deliberately; there is no user-selectable German Bluetooth channel plan.
5. Connect the Pi and laptop to the intended bench network by Ethernet or Wi-Fi. Record the
   interface name, MAC address, IP address, subnet, gateway, DNS servers, SSID/band when
   applicable, and whether addressing is DHCP or static. Do not depend solely on a hostname;
   retain a way to discover the Pi's address in the field.
6. On the Pi, use `ip -brief address` and `ip route` to confirm the expected interface and
   route. Use `timedatectl` to confirm the clock and time synchronization are healthy.
7. From the laptop, send at least 20 pings to the Pi's IP address and record packet loss and
   approximate latency. Then open an SSH session using the configured SSH key and confirm the
   reported hostname is the expected aircraft computer.
8. Transfer a non-sensitive test file from laptop to Pi and back, compare SHA-256 hashes, and
   record approximate transfer performance. This checks more than ICMP reachability.
9. Keep an SSH session and continuous ping active for at least 10 minutes while the Pi runs
   the Stage 12 load test. Confirm there are no link drops, resets, undervoltage events, or
   thermal throttling.
10. Reboot the Pi remotely and confirm it reacquires the expected network configuration and
   accepts a new SSH connection without local keyboard/display intervention. Repeat after a
   complete clean shutdown and power cycle.
11. After key-based access is proven, disable password-based remote login if it is not needed.
   Do not expose SSH directly to the public internet. Record how field access will work when
   the normal router or access point is unavailable.
12. After the Pi is installed in its final aircraft position, repeat Wi-Fi packet-loss and
   reconnect tests with the carbon frame, battery, and other radios in their final positions.
   Do not infer installed radio performance from an open-bench result.

**Pi network gate:** `DE` is active, the installed-aircraft Wi-Fi frequency is permitted,
address acquisition and time are repeatable, key-based SSH and the hash-verified transfer
pass, there is no loss during the load test, and every intended interface recovers after
reboot and full power cycle.

References:

- [Holybro UBEC 5 A specifications and voltage-selection diagram](https://holybro.com/products/ubec-5a-3-14s)
- [Raspberry Pi 5 power requirements and diagnostics](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#power-supply)
- [Raspberry Pi 5 configuration for non-PD/bench supplies](https://www.raspberrypi.com/documentation/computers/configuration.html)
- [Raspberry Pi Active Cooler instructions](https://www.raspberrypi.com/products/active-cooler/)

**Gate 12:** the Pi passes on bench power and UBEC power without undervoltage, reset,
thermal, storage, or network errors; clean shutdown and unattended network recovery are
repeatable. Otherwise leave it off the aircraft.

## Stage 13 — Mass, fit, and center-of-gravity check

Perform this first without the Pi, then repeat after any companion integration.

1. Fit the unpowered 5500 mAh battery to the tray and use two independent restraints plus a
   non-slip pad. A single hook-and-loop strap is not sufficient.
2. Check clearance through the entire restraint path. The pack must not contact sharp carbon,
   compress balance wires, pull the XT60 lead, or obstruct landing gear.
3. Weigh the complete aircraft and each removable configuration. Record battery mass and
   all-up mass.
4. Support the aircraft at opposing points through the intended center and check pitch and
   roll balance. Move the battery/rail payload to bring the center of gravity close to the
   geometric center without overstressing cables.
5. Check the battery cannot slide under firm hand acceleration in any axis.
6. Verify landing-gear clearance and that no component or wire can enter a propeller disc.
7. Re-run the compass-interference check with the charged flight battery and, later, the
   UBEC/Pi installed and operating. Relocate components if heading changes with throttle or
   load.

**Gate 13:** secure battery, documented all-up mass, centered balance, full clearance, and
no unacceptable compass/power-system interference.

## Stage 14 — Final inspection and propeller installation

Only reach this stage after all prior aircraft gates pass and an approved, controlled test
location is available.

1. Disconnect and remove the battery.
2. Perform a two-person inspection of every structural fastener, motor, prop shaft, cable,
   connector, antenna, landing leg, and battery restraint. Confirm witness marks align.
3. Check each propeller for cracks, chips, warping, or damaged hubs. Reject suspect parts.
4. Match each propeller to the verified motor rotation and X500 geometry. Holybro's manual
   uses the motor/prop colour markings; use them only after confirming rotation in Stage 10.
5. Lock each propeller using its documented mechanism and direction. Independently verify all
   four.
6. Put the aircraft on the ground before connecting the battery. Establish a no-entry circle
   around it.

**Gate 14:** two people sign off propeller type/direction/retention and the flight-area setup
is ready.

## Stage 15 — Optional manual maiden hover (no autonomy stack)

This stage is intentionally optional and assumes an operation consistent with
[`05_Governance.md`](05_Governance.md), suitable weather and site conditions, and a competent
pilot.
Use the current [PX4 first-flight guidance](https://docs.px4.io/main/en/flying/first_flight_guidelines)
and [basic multicopter flying guide](https://docs.px4.io/main/en/flying/basic_flying_mc),
along with QGroundControl's [first-flight guide](https://docs.qgroundcontrol.com/master/en/qgc-user-guide/getting_started/quick_start.html)
and [flight-readiness status](https://docs.px4.io/main/en/flying/pre_flight_checks).

### Before arming

- [ ] approved site checked against the current dipul map immediately before flight;
- [ ] dry weather, good visibility, light wind, no magnetic/electrical hazards;
- [ ] pilot, observer, roles, commands, abort point, and fire plan agreed;
- [ ] direct visual line of sight and exclusion area maintained;
- [ ] firmware/parameter checksum and configuration ID recorded;
- [ ] battery charged, balanced, restrained, and connector seated;
- [ ] correct propellers fitted and independently checked;
- [ ] GNSS has a stable fix and home position is sensible;
- [ ] heading and attitude in QGC match the real aircraft;
- [ ] QGC reports the intended flight mode ready; no unexplained pre-arm warning;
- [ ] RC link quality/range test completed according to RadioMaster/ExpressLRS guidance;
- [ ] Return height, geofence, RC loss, and battery actions reviewed for this site;
- [ ] Pi/autonomy stack absent or powered down; no unvalidated offboard command source;
- [ ] SiK configuration and supporting RF evidence recorded if the optional link is fitted.

### Flight card

1. Arm in a manual stabilized mode at the marked takeoff point. Listen and watch for
   abnormal vibration or unequal motor response; disarm immediately if seen.
2. Lift positively to roughly 1.5–2 m rather than skimming in ground effect.
3. Hold for 10–20 seconds with minimal inputs. Check roll, pitch, yaw, vibration, heading,
   and battery telemetry.
4. Make only small commanded translations and yaw inputs. Do not test autonomous modes,
   aggressive manoeuvres, range, endurance, or airborne failsafes.
5. Land while substantial battery margin remains. Disarm, wait for propellers to stop, then
   disconnect the flight battery.

### After landing

1. Check motor, ESC, connector, battery, power module, and fastener temperature by cautious
   approach/measurement. Compare all four motors and ESCs.
2. Inspect witness marks, props, frame, battery restraint, and wiring.
3. Download the `.ulg` log before the next flight. Review estimator warnings, vibration,
   clipping, GPS quality, compass consistency, battery voltage/current, RC link quality,
   actuator outputs, and arming/failsafe events.
4. Record every anomaly, including “minor” oscillation or warm connectors. Do not fly again
   until unexplained anomalies are closed.

**Gate 15:** controlled takeoff/hover/landing, clean log, no abnormal heat/vibration,
and no unresolved warning.

## Handoff state for Month 1 software integration

After the hardware baseline passes, preserve it:

1. Export PX4 parameters and download the final baseline `.ulg` log.
2. Save photos of wiring, port allocation, motor numbering, antenna placement, and center of
   gravity.
3. Image the clean Pi microSD and record its OS image/version and checksum.
4. Label the baseline `hardware-ready/no-offboard-control` and tag the documentation commit.
5. Preserve the SiK-to-QGroundControl results separately from the Pi network results. They
   establish two independent links; they do not prove a Pixhawk–Pi–laptop data path.

The next integration guide must make and record the following stack-dependent decisions:

- **Pixhawk–Pi physical transport:** direct `TELEM2` UART, Pixhawk Ethernet, or a USB-to-serial
  adapter. Confirm voltage levels, connector pinout, hardware flow control, stable Linux
  device naming, baud rate, and which process owns the interface.
- **PX4 protocol:** uXRCE-DDS for the planned ROS 2 integration, MAVLink through a router, or
  deliberately separated links for both. Do not assign MAVLink and uXRCE-DDS to the same
  serial port, and do not allow two processes to open one UART.
- **Pi–laptop application path:** ROS 2/DDS discovery, an explicit DDS discovery server,
  MAVLink forwarding, or another routed interface. Define addressing, firewall rules,
  interface selection, and whether the field network has infrastructure or must be created
  by the laptop/Pi. Whichever component becomes the access point must preserve regulatory
  country `DE` and the Stage 12 installed-UAS band/channel restrictions; record the active
  frequency again under the final application traffic load.
- **Time source:** define how the laptop, Pi, Pixhawk, and ROS 2 timestamps are related and how
  they recover when internet time is unavailable.
- **Command authority:** define which component may arm, change mode, or send offboard
  setpoints, and how RC/manual control takes priority. A working network connection must not
  automatically grant command authority.

The stack-dependent acceptance sequence should then be:

1. Connect the selected Pixhawk–Pi interface with propellers removed and offboard command
   output disabled.
2. Validate receive-only Pixhawk telemetry at the Pi, including message/topic identity,
   expected rates, timestamps, and sustained operation.
3. Expose only the intended telemetry to the laptop and verify it does not create routing
   loops, duplicate vehicle identities, duplicate DDS participants, or competing GCS links.
4. Test every boot order and automatic restart: Pixhawk first, Pi first, laptop first, and
   each component reconnecting after loss.
5. Measure end-to-end latency, update rate, packet loss, CPU load, and bandwidth under the
   intended workload; repeat on the actual field network and aircraft power supply.
6. Inject Pi–Pixhawk and Pi–laptop link loss separately. Confirm PX4, the Pi software, QGC,
   and the operator report and recover from the correct failure without unintended commands.
7. Only after the receive-only path passes, enable uXRCE-DDS and the project's nodes. Permit
   offboard command output under a separate restrained/tethered, propeller-free test plan
   with explicit RC override, timeout, and failsafe acceptance criteria.

Do not enable automatic arming, offboard control, or ROS 2 command output as part of this
guide.

## Build and acceptance record

Copy this table into a dated build-log file and attach photos, parameter exports, charger
records, and `.ulg` files.

| Item | Recorded value |
|---|---|
| Aircraft ID | |
| Build date / builder / inspector | |
| Pixhawk 6X serial / hardware revision | |
| Power-module model / serial | |
| M10 model / serial / orientation | |
| PX4 version / firmware hash | |
| QGroundControl version | |
| Parameter-export filename / checksum | |
| Pixhawk SD make/model/capacity | |
| Motor output → physical corner map | |
| Motor rotation at each corner | |
| Propeller type at each corner | |
| TX16S EdgeTX / ELRS versions | |
| XR4 ELRS version / binding ID (not the secret phrase) | |
| ELRS regulatory domains / band / packet rate / RF power | |
| TX16S/XR4 product variant / CE-DoC evidence | |
| SiK model / firmware / frequency / power / bandwidth / duty cycle | |
| SiK CE-DoC / antenna / reconfiguration method | |
| SiK–QGC duration / link metrics / reconnect / loss-test result | |
| Flight battery serial / mass / cell IR if available | |
| Empty mass / flight mass / CG location | |
| Battery voltage: meter vs PX4 | |
| Current-sensor calibration reference | |
| RC-loss / data-link-loss / kill-switch results | |
| Pi model / OS image / EEPROM / SD checksum | |
| UBEC output no-load / loaded / at Pi | |
| Pi load-test temperature / power diagnostics | |
| Pi network interface / address plan / loss / latency / transfer / recovery | |
| Pi/laptop Wi-Fi country / active band / channel / frequency | |
| Legal classification and evidence | |
| Operator/pilot/site records | |
| Open defects / deviations | |
| Gate approvals (0–15) | |

## Primary reference index

- [Holybro X500 v2 product documentation](https://docs.holybro.com/drone-development-kit/px4-development-kit-x500v2)
- [Holybro X500 v2 frame assembly manual index](https://docs.holybro.com/company/user-manuals/drone-dev-kit)
- [PX4 X500 v2 build/configuration example](https://docs.px4.io/v1.14/en/frames_multicopter/holybro_x500v2_pixhawk6c)
- [Pixhawk 6X wiring quick start](https://docs.px4.io/main/en/assembly/quick_start_pixhawk6x)
- [PX4 multicopter configuration](https://docs.px4.io/main/en/config_mc/)
- [QGroundControl Vehicle Setup](https://docs.qgroundcontrol.com/master/en/qgc-user-guide/setup_view/setup_view.html)
- [RadioMaster manuals](https://radiomasterrc.com/pages/user-manuals)
- [RadioMaster certification documents](https://radiomasterrc.com/pages/certificatiion)
- [ExpressLRS firmware options](https://www.expresslrs.org/quick-start/firmware-options/)
- [ExpressLRS Lua transmission-power settings](https://www.expresslrs.org/quick-start/transmitters/lua-howto/)
- [Raspberry Pi 5 getting started](https://www.raspberrypi.com/documentation/computers/getting-started.html)
- [Raspberry Pi wireless-country configuration](https://www.raspberrypi.com/documentation/configuration/)
- [Netplan Wi-Fi regulatory-domain/band/channel reference](https://netplan.readthedocs.io/en/latest/netplan-yaml/#properties-for-device-type-wifis)
- [ISDT K1 charger manual](https://www.isdt.co/down/pdf/K1.pdf)
- [German UAS rules and regulatory sources](05_Governance.md)
