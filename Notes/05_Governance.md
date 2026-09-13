# German UAS Rules for the First Sim-to-Real Aircraft

**Regulatory snapshot:** 2 September 2026  
**Project scope:** civil operation in Germany of the Holybro X500 v2 described in
[`04_Hardware.md`](04_Hardware.md), below 25 kg MTOM, initially for manual and automatic
research/test flights.

This note collects the legal and regulatory theory that determines whether and how the
project may be operated. Hardware settings, assembly steps, test procedures, and operational
checklists remain in [`06_Setup.md`](06_Setup.md).
This is an engineering summary, not legal advice. Rules, geographical zones, temporary
restrictions, and general frequency allocations must be checked again before each relevant
test.

## Governing framework

Civil UAS operations in Germany are governed principally by:

- Regulation (EU) 2018/1139, the aviation framework regulation;
- Delegated Regulation (EU) 2019/945, which covers UAS product requirements and class
  identification;
- Implementing Regulation (EU) 2019/947, which establishes the `open`, `specific`, and
  `certified` operational categories;
- the German Aviation Act (`LuftVG`), Aviation Regulation (`LuftVO`), and Aviation Licensing
  Regulation (`LuftVZO`), including German insurance and geographical-zone rules; and
- German spectrum law and the Bundesnetzagentur's general frequency allocations.

The rules are risk based. A research, hobby, or commercial label does not by itself select
the operating category.

## The project's decisive classification question

The X500 must not be called "privately built" merely because the owner assembled it. Under
EU law, a privately built UAS is made or assembled for the builder's own use from separately
marketed parts or subassemblies. A UAS assembled from a set of parts placed on the market as
one ready-to-assemble kit is expressly excluded.

For an aircraft of this mass, an outdoor Open/A3 route exists only if at least one of these
bases can be evidenced:

1. the exact UAS bears a valid C2, C3, or C4 class-identification label, is accompanied by the
   corresponding EU declaration of conformity, and remains compliant with that class;
2. the exact unclassified UAS was placed on the EU market before 1 January 2024 and therefore
   qualifies as a legacy UAS under Article 20 of Regulation (EU) 2019/947; or
3. it is genuinely privately built within the EU definition, rather than assembled from one
   ready-to-assemble kit.

The Holybro X500 v2 development kit appears to be one ready-to-assemble kit and the project
currently records no C-class label or pre-2024 placing-on-the-market evidence. On those
facts, **Open/A3 is not established**. If neither class/legacy evidence nor a different valid
basis is found, outdoor flight belongs in the `specific` category and requires the applicable
authorisation before operation. A CE mark alone is not a C-class identification label and
does not establish eligibility for the Open category.

The relevant date for the legacy rule is when the product was first made available on the
EU market, not simply when this project bought or assembled it. Evidence should identify the
exact product/variant and its market history. Material modifications to a class-marked UAS
can also invalidate reliance on its class unless the changes are permitted by the
manufacturer's instructions.

Authoritative interpretation: [EASA Open-category overview](https://www.easa.europa.eu/en/domains/drones-air-mobility/operating-drone/open-category-low-risk-civil-drones),
[EASA definition of privately built and ready-to-assemble kits](https://www.easa.europa.eu/en/document-library/easy-access-rules/online-publications/easy-access-rules-unmanned-aircraft-systems?erules-id=ERULES-1963177438-15550),
and [dipul on legacy UAS](https://www.dipul.de/homepage/de/informationen/kategorisierung-des-drohnenbetriebs/offene-kategorie/).

## Enclosed indoor tests

EASA's accepted guidance excludes indoor operations from Regulation (EU) 2019/947 where the
operation is in a building or comparably closed space and the likelihood of the aircraft
escaping into outside airspace is very low. "Indoors" is therefore a property of the
containment, not merely a roof or a convenient description.

This exclusion does not remove the property owner's rules, occupational and general safety
duties, fire rules, civil liability, privacy/data-protection law, or radio-spectrum
requirements. An open-sided shelter or a site from which the aircraft could readily escape
into outside airspace should not be treated as an indoor operation.

Source: [EASA Easy Access Rules, GM1 Article 1](https://www.easa.europa.eu/en/document-library/easy-access-rules/online-publications/easy-access-rules-unmanned-aircraft-systems?erules-id=ERULES-1963177438-15550).

## Open category and A3 theory

This section applies only if one of the valid Open-category aircraft bases above is proven.
Open-category operation needs no prior operational authorisation, but every condition must
remain satisfied throughout the operation. If any condition is not met, the operation is
not "Open" and normally moves to the `specific` category.

General Open-category conditions include:

- MTOM below 25 kg;
- no flight over assemblies of people and the applicable separation from uninvolved people;
- continuous visual line of sight (`VLOS`), except for the narrowly defined follow-me or
  adjacent UA-observer arrangements;
- no more than 120 m from the closest point of the Earth's surface, subject to the regulation's
  narrow obstacle exception;
- no carriage of dangerous goods and no dropping of material; and
- compliance with all applicable geographical-zone and airspace restrictions.

For A3 specifically:

- the remote pilot must reasonably expect that no uninvolved person will be endangered
  anywhere within the range of the operation for its entire duration;
- the operation must remain at least 150 m horizontally from residential, commercial,
  industrial, and recreational areas; and
- the A1/A3 online theoretical competency is required for this aircraft.

The 150 m rule is additional to, not a substitute for, excluding uninvolved people. EASA's
accepted means of compliance estimates a minimum horizontal distance to a person entering
the area as no less than 30 m, no less than the flight height (the 1:1 rule), and no less than
the distance the aircraft would cover in two seconds at maximum speed. The operation must be
adjusted or stopped when safety can no longer be assured.

Primary sources: [Regulation (EU) 2019/947 and associated EASA AMC/GM](https://www.easa.europa.eu/en/document-library/easy-access-rules/online-publications/easy-access-rules-unmanned-aircraft-systems?erules-id=ERULES-1963177438-19528)
and [dipul Open category](https://www.dipul.de/homepage/de/informationen/kategorisierung-des-drohnenbetriebs/offene-kategorie/).

## Automatic flight is not autonomous flight

EU terminology is narrower than common robotics usage:

- **Automatic operation** follows programmed instructions while the remote pilot can
  intervene at any time. It can be conducted in the Open category if every other Open/A3
  condition is met.
- **Autonomous operation** is one in which the unmanned aircraft operates without the remote
  pilot being able to intervene. It is prohibited in the Open category and requires the
  `specific` or, for sufficiently high risk, `certified` framework.

Loss-link and emergency-response phases do not become "autonomous operations" merely because
the pilot temporarily cannot intervene. A waypoint, mapping, SLAM, or avoidance function is
not automatically illegal in Open/A3, but the remote pilot must retain the ability and means
to intervene and remains responsible for the flight. FPV does not replace VLOS. An adjacent
UA observer may assist the remote pilot, with clear and effective communication, but may not
be positioned remotely as a relay to extend Open-category range.

EASA guidance also states that one remote pilot should operate only one UA at a time. The
project's planned multi-UAV/swarm work should therefore be treated as a `specific`-category
design problem unless each aircraft has its own qualified remote pilot and all other rules
are met.

Source: [EASA on automatic versus autonomous operation](https://www.easa.europa.eu/en/faq/116449)
and [EASA UAS.OPEN.060 AMC/GM](https://www.easa.europa.eu/en/document-library/easy-access-rules/online-publications/easy-access-rules-unmanned-aircraft-systems?erules-id=ERULES-1963177438-19528).

## German operator, pilot, and insurance requirements

For this aircraft:

- The UAS operator must register with the LBA because the aircraft exceeds 249 g. The
  operator and remote pilot are distinct legal roles even when one person performs both.
- The operator receives one e-ID, which must be applied to every operated aircraft. Where
  direct remote identification is legally required for the relevant class or authorisation,
  the full operator-registration string must also be loaded into that system and it must be
  active and current. The three secret verification characters used for electronic loading
  must not appear on the external label or be disclosed.
- German aviation liability insurance is mandatory. The policy must actually cover this
  UAS, its mass, purpose, and intended operation; proof of insurance must be carried during
  operation.
- The normal minimum age for a remote pilot in Germany is 16. A younger person may operate
  only under the applicable exception and direct supervision of a qualified responsible
  remote pilot.
- In Open/A3 the remote pilot needs a valid EU A1/A3 competency certificate and must carry
  proof. The certificate is valid for five years, subject to the revalidation rules.

The operator must designate a remote pilot for every flight, establish procedures suited to
the operation and risk, ensure supporting personnel are competent and familiar with those
procedures, and inform every involved person in the A3 operating area of the risks and obtain
their explicit agreement to participate.

Sources: [dipul registration and qualification](https://www.dipul.de/homepage/de/informationen/allgemeines/registrierung-qualifikation/),
[dipul minimum age and insurance](https://www.dipul.de/homepage/de/informationen/allgemeines/mindestalter-und-versicherungspflicht/),
and [EASA operator responsibilities](https://www.easa.europa.eu/en/document-library/easy-access-rules/online-publications/easy-access-rules-unmanned-aircraft-systems?erules-id=ERULES-1963177438-19528).

## Remote-pilot duties in Open operations

Before flight, the remote pilot must hold the required competency, obtain current
geographical-zone information, inspect the operating environment for obstacles and
uninvolved people, ensure the UAS can safely complete the flight, check direct remote
identification when applicable, and verify that payload and mass limits are respected.

During flight, the remote pilot must:

- be fit for duty and not be impaired by alcohol, psychoactive substances, injury, fatigue,
  medication, illness, or another cause;
- keep VLOS, scan the surrounding airspace, avoid collision, and discontinue the operation
  if it risks aircraft, people, animals, the environment, or property;
- give practical priority to manned aircraft and land when adequate separation cannot be
  assured;
- remain able to control the aircraft and follow the operator's procedures and applicable
  manufacturer limitations;
- comply with geographical-zone conditions; and
- activate a green flashing light on the aircraft when operating at night.

Operations must not be conducted close to or inside an ongoing emergency response unless the
responsible emergency services permit it.

Source: [EASA UAS.OPEN.060](https://www.easa.europa.eu/en/document-library/easy-access-rules/online-publications/easy-access-rules-unmanned-aircraft-systems?erules-id=ERULES-1963177438-19528).

## Accidents and occurrence reporting

An accident or safety occurrence can create reporting duties independently of insurance or
internal project logging. Section 7 LuftVO requires reportable civil-aircraft accidents to
be notified to the German Federal Bureau of Aircraft Accident Investigation (`BFU`) without
delay and preserves additional reporting duties to aviation authorities. Regulation (EU)
No 376/2014 generally excludes uncertified UAS for which no certificate or declaration is
required, but that exclusion does not apply when the occurrence caused fatal or serious
injury or involved an aircraft other than an unmanned aircraft. Specific-category
authorisations and organisational status may impose broader reporting requirements.

The applicable reporting route must therefore be assessed after any injury, collision,
fly-away, airspace conflict, loss of containment, or comparable serious event; potential
evidence and flight records must not be discarded merely because the aircraft is small.

Sources: [section 7 LuftVO](https://www.gesetze-im-internet.de/luftvo_2015/__7.html) and
[EASA occurrence-reporting rules](https://www.easa.europa.eu/en/document-library/easy-access-rules/online-publications/easy-access-rules-occurrence-reporting?page=3).

## Specific category

An operation that fails any Open-category condition—such as an ineligible unclassified
post-2023 kit, true autonomous operation, BVLOS, operation above 120 m, or an incompatible
people/site scenario—normally requires the `specific` category.

Specific-category operation generally requires an operational risk assessment and an
operational authorisation under Article 12 of Regulation (EU) 2019/947 before flight. A
published standard scenario may instead permit an operator declaration, but only when the
aircraft, operation, and operator satisfy every condition of that scenario. A Light UAS
Operator Certificate (`LUC`) is an organisational privilege, not a shortcut for an initial
project. Direct remote identification is generally required throughout specific-category
operation; the precise technical and operational requirements are controlled by the declared
scenario or authorisation.

The competent authority is determined by the operator's main residence or registered place
of business, not by the test site alone. In Germany, several federal states have delegated
specific-category responsibility to the LBA; the others retain it with the state aviation
authority. The authorisation defines the binding operating volume, aircraft and technical
requirements, pilot competence, procedures, mitigations, records, and validity. A separate
permission or clearance can still be necessary for a geographical zone or controlled
airspace.

Source: [dipul Specific category](https://www.dipul.de/homepage/en/information/categorizing-drone-operations/specific-category/)
and [dipul authority services](https://www.dipul.de/homepage/de/antraege-behoerdendienste/).

## German geographical zones and airspace

The dipul map is an essential planning aid, but it does not replace the legal text, live
airspace information, NOTAMs, temporary restrictions, local permissions, or an assessment
of conditions that cannot be mapped. The map must be checked using current data for the
whole planned and contingency volume immediately before flight.

Section 21h LuftVO defines, among others, the following geographical zones and conditions:

| Area | Principal condition under section 21h LuftVO |
|---|---|
| Aerodromes other than airports: above or within 1.5 km | Specific-category operation or consent of the responsible air supervision/flight-management/aerodrome operator |
| Airports: within the stated 1 km boundary and extended-runway volumes | Specific-category operation |
| Industrial plants, prisons/forensic facilities, military facilities/organisations, central energy infrastructure, and specified biosafety facilities: above or within 100 m | Express consent of the responsible body or facility operator |
| Constitutional bodies, senior authorities, diplomatic/consular premises, international organisations, police and security-authority premises: above or within 100 m | Express consent of the responsible body or facility operator |
| Federal highways, federal waterways, and railways: above or within 100 m | One of the statutory alternatives must apply: relevant specific-category risk treatment, express consent, the height/distance corridor, or the narrow waterway-crossing rule |
| Nature reserves, national parks, Natura 2000 sites, and European bird-protection areas | Express nature-authority consent, an applicable state-law rule, or—except in national parks—all statutory non-recreational/height/necessity conditions |
| Residential property | Express consent of the rights-affected owner/user, or one of the narrow statutory exceptions; the X500 does not qualify for the sub-250 g exception |
| Outdoor pools, bathing beaches, and similar sites | Only outside operating or bathing hours |
| Control zones | Air-traffic-control clearance under section 21 LuftVO |
| Hospitals: above or within 100 m | Express consent of the facility operator |
| Accident/emergency sites and specified mobile military facilities/troops: above or within 100 m | Consent of the responsible incident commander |

Temporary geographical zones and flight-restriction areas may add further conditions. Some
dynamic areas, especially emergency sites, cannot be completely represented on a static
map. State nature-conservation rules, local orders, and the right to use the take-off/landing
property also remain relevant.

Sources: [section 21h LuftVO](https://www.gesetze-im-internet.de/luftvo_2015/__21h.html),
[dipul geographical-zone explanation](https://www.dipul.de/homepage/de/informationen/geografische-gebiete/rechtsgrundlagen/),
and [dipul map](https://maptool-dipul.dfs.de/).

## Radio-spectrum and equipment rules

Every intentional transmitter is independently regulated. A lawful aviation operation does
not authorise unlawful RF use, and selecting an EU-named firmware profile does not by itself
prove conformity. The exact transmitter, antenna, firmware, modulation, occupied bandwidth,
frequency access/mitigation behaviour, radiated power, and duty cycle must fit both the
equipment conformity documentation and the applicable German allocation.

Power limits are commonly stated as ERP or EIRP and therefore include antenna gain; a
software display of conducted transmitter power is not directly equivalent. Equipment must
be covered by the applicable EU Radio Equipment Directive conformity assessment and used
within its declared conditions. Higher-gain or undocumented antennas can change compliance.

### Links relevant to this aircraft

| Link | German regulatory theory |
|---|---|
| 433 MHz SiK telemetry | In 433.05–434.79 MHz, the current SRD allocation provides 1 mW ERP without the listed duty-cycle condition, or 10 mW ERP with at most 10% duty cycle. A 10 mW, 100% duty-cycle route exists only in 434.04–434.79 MHz with occupied bandwidth no greater than 25 kHz. A nominal 100 mW SiK radio therefore cannot be used at its factory capability merely because it is sold as a 433 MHz product. Frequency hopping across unsupported frequencies, bandwidth, antenna gain, and equipment conformity remain independent gates. |
| ExpressLRS at 2.4 GHz | Qualifying broadband data equipment in 2400–2483.5 MHz may use up to 100 mW EIRP subject to required frequency-access/interference-mitigation techniques and power-density limits. The exact EU/LBT hardware and firmware combination must establish compliance; the limit is a ceiling, not a configuration recommendation. |
| ExpressLRS sub-GHz | The 863–870 MHz region contains several allocations with different power, bandwidth, access/mitigation, network-role, and duty-cycle conditions. There is no single generic "868 MHz = legal" rule. The exact ExpressLRS mode must fit an applicable allocation and its EU conformity documentation. |
| Onboard 2.4 GHz Wi-Fi | Qualifying WLAN/broadband equipment can use 2400–2483.5 MHz under the applicable 100 mW EIRP and mitigation/power-density conditions. |
| Onboard 5 GHz Wi-Fi | UAS use in the 5150–5250 MHz allocation is restricted to 5170–5250 MHz. The 5250–5350 MHz allocation does not permit aircraft, and 5470–5725 MHz use is prohibited aboard UAS. Equipment and access-point behaviour must keep the airborne link inside the permitted allocation. |

The implementation guide intentionally uses conservative configurations, but conservative
power alone cannot cure an unsupported frequency range, bandwidth, duty cycle, antenna, or
equipment-conformity problem.

Primary sources: [Bundesnetzagentur Vfg. 91/2025 (SRD)](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/Frequenzen/Allgemeinzuteilungen/_DL/vfg91_2025.pdf?__blob=publicationFile&v=3),
[Bundesnetzagentur Vfg. 136/2022 as amended by Vfg. 49/2023 (5 GHz WLAN)](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/Frequenzen/Allgemeinzuteilungen/_DL/MobilfunkDectWlanCBFunk/vfg136_2022.pdf?__blob=publicationFile&v=2),
and the [Bundesnetzagentur general-allocation index](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/Frequenzen/Allgemeinzuteilungen/start.html).

## Cameras, mapping sensors, and privacy

Aviation permission does not grant permission to collect or publish personal data. Images,
audio, radio identifiers, vehicle registrations, precise locations, and sensor combinations
may identify people directly or indirectly. If the activity is not exclusively personal or
household use, processing personal data generally falls within the GDPR and German data
protection law. It needs a lawful basis and compliance with purpose limitation, data
minimisation, transparency, security, retention, and data-subject rights. Public release of
images also raises personality and image-publication rights.

The project's mapping and perception purpose should therefore be designed to avoid capturing
uninvolved people or private areas where possible. A live feed used only for control is not
automatically equivalent to recording or publishing it, but it can still interfere with
privacy depending on its content and use. Flights over residential property are separately
restricted by section 21h LuftVO, and images of highly private areas can also engage civil or
criminal law.

Sources: [German Data Protection Conference guidance on video surveillance](https://www.bfdi.bund.de/SharedDocs/Downloads/DE/DSK/Orientierungshilfen/OH_Video%C3%BCberwachung-n-%C3%B6-Stellen.pdf?__blob=publicationFile&v=5)
and [DSK position paper on camera drones](https://www.datenschutzkonferenz-online.de/media/oh/20190116_oh_positionspapier_kameradrohnen.pdf).

## Project interpretation

Until the missing aircraft-classification evidence is resolved, the regulatory baseline is:

- software-only simulation is unaffected by flight-operation rules;
- genuinely enclosed indoor tests may use the EASA indoor exclusion, while retaining RF,
  property, safety, privacy, and insurance review;
- no outdoor flight should rely on Open/A3 merely because the X500 was self-assembled;
- an outdoor Open/A3 test is available only after a valid class, legacy, or genuinely
  privately-built basis is documented and every Open/A3, German, site, and RF condition is
  met; otherwise obtain the applicable specific-category authorisation; and
- in Open/A3, the autonomy stack must function as an automatic system with a qualified remote
  pilot continuously able to intervene. True autonomy, BVLOS, or one-pilot swarm operation
  belongs outside the Open-category baseline.

The practical evidence, configuration, and test gates that implement these conclusions are
maintained in the hardware setup guide rather than duplicated here.
