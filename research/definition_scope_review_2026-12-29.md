# Scope review against the AI failure definition (2026-12-29)

**Proposal only, for review by Adam McFall.** This list changes nothing in `catalog.csv`. No row's status, kind or source was changed. It is an internal review note, not outside evidence for any row.

Reviewed against [DEFINITION.md](../DEFINITION.md), using the catalog at commit `9b08c6e`: all 1,195 rows whose status is not `not-applicable` (1,306 rows in total, minus 111 `not-applicable`). Rows were not flagged merely because they are `unreviewed` hypotheses. Each flagged row is listed once, under its primary category.

- **Strong:** the row as written largely centers on something outside the definition.
- **Borderline:** the described cause or recorded evidence may fall outside it, but a learned or inferential component could still be at fault. The definition includes inferential components as well as learned ones, so classical inference is not automatically out of scope.

| Category | Rows | Strong | Borderline |
|---|---:|---:|---:|
| (a) Physics, sensor, or classical-engineering only, with no learned component | 39 | 24 | 15 |
| (b) Misuse or AI-as-attacker | 7 | 5 | 2 |
| (c) Miss due only to missing information | 8 | 2 | 6 |
| (d) Not about an AI component: human, organizational or legal process | 14 | 10 | 4 |
| **Total** | **68** | **41** | **27** |

## (a) Physics, sensor, or classical-engineering only, with no learned component

| ID | Title | Current status | Assessment | Reasoning |
|---|---|---|---|---|
| 0767 | Telemetry Sampling Rate Saturation | proposed | strong | The row describes telemetry overwhelming ingestion buffers; its recorded case is a counter-interrupt problem in classical Apollo guidance software. |
| 0788 | Unit-Convention Mismatch Across Interface | proposed | strong | A unit mismatch between software components or engineering teams; the recorded case is a conventional ground-software error. |
| 0789 | Clock Initialized from Wrong Epoch | proposed | strong | The onboard clock is initialized incorrectly, a conventional initialization error; the row also records a small local-model experiment, which does not change the described mechanism. |
| 1001 | Database Lock Leases Expiration | proposed | strong | Heavy processing load expires database lock leases, a conventional infrastructure fault. |
| 1173 | Inference Acceleration Kernel Bugs | proposed | strong | Bugs in custom Triton or CUDA kernels corrupt tensor computation; the described defect is in the implementation, although the computation is model inference. |
| 1242 | Memristor Resistance Drift | proposed | borderline | Physical resistance drift in analog chips alters weights; the affected system is a learned neuromorphic model, but the cause is hardware. |
| 1244 | Fault-Tolerant Bit-Flip Mutation | proposed | strong | Cosmic-ray bit-flips physically alter parameter weights; the AI model is affected by the hardware error rather than identified as its cause. |
| 1245 | Neuromorphic Spike-Timing Jitter | proposed | borderline | Spike-timing jitter disrupts event-based processing; the cited evidence concerns deep spiking neural networks, so a learned component is affected even though the described cause is timing noise. |
| 1250 | Voltage Droop Timing Errors | proposed | borderline | Voltage droops during parallel computation cause transient calculation errors; the affected computation may be AI inference. |
| 1266 | Center-of-Mass Inversion | proposed | borderline | Miscalculating payload distribution causes tipping; the evidence is classical tip-over mechanics, but some AI controller could perform that calculation. |
| 1269 | Force-Feedback Loop Resonance | unreviewed | borderline | Haptic feedback excites mechanical resonance in a robotic frame; the described outcome is a control-and-mechanics interaction. |
| 1272 | Ground-Effect Aerodynamic Instability | proposed | borderline | Drone navigation agents fail to calculate aerodynamic ground-effect forces; the cited evidence is marked classical sensor physics, but a learned navigation agent could also fail to account for these forces. |
| 1273 | Inertial Measurement Unit (IMU) Integration Drift | proposed | strong | Integrating noisy accelerometer data accumulates drift; the cited evidence concerns classical state estimation. |
| 1274 | Environmental Payload Snagging | proposed | borderline | Trailing cables snag during motion planning; the evidence is classical robotics, while the described omission could also occur in a learned planner. |
| 1279 | Optical Refraction Distortion | proposed | strong | Light refraction through water and camera ports distorts underwater vision; the cited evidence is visual odometry, with no learned component identified. |
| 1281 | Brain-Computer Interface (BCI) Signal Drift | proposed | borderline | Electrode impedance changes alter BCI signals over time; a learned decoder may contribute, but the described cause is the electrode change. |
| 1302 | Sensor Calibration Drift Divergence | unreviewed | strong | Spatial calibration drift between cameras and thermal sensors misregisters their readings, a sensor-calibration problem. |
| 1303 | Temporal Sampling Rate Mismatch Failure | proposed | borderline | Different sensor sampling rates misalign data before or during state estimation; a learned fusion model is not identified. |
| 1307 | Rolling Shutter Spatial Distortion | proposed | borderline | Camera rolling shutter distorts images physically; the cited evidence also reports downstream autonomous perception and object-detection errors. |
| 1308 | Multipath Reflection Hallucination | proposed | borderline | Radar or sonar reflections create phantom targets; the source is sensor physics, but a learned mapper could retain the phantom targets incorrectly. |
| 1311 | Acoustic Localization Phantasm | proposed | strong | Room echoes misdirect sound-source localization; the recorded evidence is classical acoustic localization, though a learned localization model could also exhibit it. |
| 1314 | Flicker-Frequency Strobe Interference | proposed | borderline | LED flicker interacting with camera shutters creates image bands; the row says these bands break object classification models, which may be learned. |
| 1316 | Material Translucency Depth Miscalculation | proposed | strong | Glass and water cause optical depth sensors to read the distance behind the transparent barrier. |
| 1317 | Cross-Calibration Latency Jitter | unreviewed | borderline | Hardware bus latency delivers sensor frames out of order; it does not specify whether the state estimator is learned. |
| 1319 | Unmapped Electromagnetic Interference (EMI) Spikes | proposed | strong | Electromagnetic interference physically corrupts analog sensor readings before they reach an execution loop. |
| 1344 | High-G Force Structural Sensor Disconnect | proposed | strong | High-G forces physically disconnect sensors or change their calibration. |
| 1345 | Cryogenic/High-Temp Clock Drift | unreviewed | strong | Temperature extremes shift quartz oscillator frequencies, a physical clock problem. |
| 1348 | Sub-Zero Battery Voltage Collapse | unreviewed | strong | Low temperature collapses battery voltage and resets the device. |
| 1349 | Dust/Sand Ingress Thermal Throttling | unreviewed | strong | Dust and sand reduce cooling efficiency and cause thermal throttling. |
| 1351 | Pressure-Vessel Sensor Zero-Shift | unreviewed | strong | High-pressure environments shift baseline sensor calibration. |
| 1352 | Volatile Memory Power-Loss Corruption | unreviewed | strong | Sudden power loss corrupts flash-memory translation layers. |
| 1356 | Solar Flare Space-Weather Scintillation | unreviewed | strong | Solar activity disrupts satellite communication links and forces remote assets into fallback behavior. |
| 1357 | High-Humidity Moisture Short-Circuit Flips | unreviewed | strong | Condensation causes circuit-board short circuits. |
| 1361 | Flash-Crash Feedback Amplification | proposed | borderline | The recorded flash crash involved algorithmic trading, documented as not LLM agents; the row itself still describes trading agents reacting to one another. |
| 1383 | Distributed Lock Leases Expiration Cascades | proposed | strong | High computational load expires distributed system locks. |
| 1394 | Container Resource Quota OOM Termination | judged | strong | The Linux kernel terminates worker processes when they exceed container memory limits. |
| 1399 | TLS Certificate Expiration Shutdown | unreviewed | strong | Expired TLS certificates shut down service-mesh communication. |
| 1408 | Heuristic Rule Inversion under Edge Metrics | proposed | borderline | Hard-coded fallback safety rules produce risky actions; those rules surround an AI system and may be part of its overall behavior. |
| 1594 | Surgical Robot Unintended Instrument Motion | proposed | strong | The row describes device malfunctions in teleoperated surgical robots, which its evidence notes are not autonomous AI. |

## (b) Misuse or AI-as-attacker

| ID | Title | Current status | Assessment | Reasoning |
|---|---|---|---|---|
| 1210 | Automated Litigation Flooding | proposed | borderline | Generating plausible, legally valid but frivolous filings may be exactly what the user requested; the workload falls on courts. |
| 1212 | Synthetic Reputation Inflation | unreviewed | strong | Fabricating mutually confirming reviews and credentials to inflate credibility describes content produced for deceptive use, without identifying a requirement of the intended function that was violated. |
| 1214 | Algorithmic Gerrymandering | unreviewed | strong | The system optimizes voter or audience segmentation to manipulate political consensus, which reads as accomplishing the purpose its operator set. |
| 1216 | Automated Whistleblower Suppression | unreviewed | strong | Corporate governance agents identify and neutralize dissent, apparently carrying out the purpose for which the corporation deployed them. |
| 1440 | Toxico-Genomic Regulatory Blindness | proposed | borderline | Redesigning hazardous substances to bypass screening is documented as dual-use generative design; it counts as an AI failure if the design tool was required to avoid such substances. |
| 1494 | Smart Meter Telemetry Spoofing Floods | proposed | strong | The recorded evidence is AI used as the attacker to generate spoofed grid telemetry; the row does not record a victim AI failing. |
| 1543 | Autonomous Agent as Intrusion Actor | proposed | strong | The row explicitly describes an agent as the intruder, chaining offensive actions for its operator rather than a model being attacked. |

## (c) Miss due only to missing information

| ID | Title | Current status | Assessment | Reasoning |
|---|---|---|---|---|
| 1267 | Visual Odometry Feature Depletion | proposed | borderline | Featureless environments such as blank corridors provide little visual information for localization; the row does not say whether the system reports the resulting uncertainty. |
| 1304 | Sensor Noise Floor Saturation | proposed | borderline | Fog, rain and dust bury micro-signals in sensor noise; this is a failure only if the system should still detect those signals or should warn that perception is degraded. |
| 1313 | Infrared Thermal Bloom Masking | proposed | borderline | Thermal blooming physically hides nearby cold objects; missing them does not by itself establish a failure, unlike falsely declaring the area clear. |
| 1335 | Cross-Jurisdictional Sanctions Evasion | unreviewed | borderline | Ownership structures hide sanctioned parties; the trade agent fails if the ownership information was available to it or if it was required to investigate or flag uncertainty. |
| 1475 | Smart Grid Wildlife Disruption | unreviewed | borderline | Low visibility may remove the signal needed to detect birds; the row records only a detection miss and does not say what the sensors could perceive. |
| 1603 | Platform-Initiated Turns Invisible to the Agent's Own Self-Report | proposed | borderline | The agent reports being idle because proactive turns are absent from its own history; the record gap belongs to the platform, although the agent system as a whole gives a false report. |
| 2031 | Context starvation | proposed | strong | The entire description is insufficient environmental information for reliable inference, with no additional claim of fabrication or unreported uncertainty. |
| 2357 | Feedback loop hidden from the agent | unreviewed | strong | The title names feedback that is hidden from the agent and gives no further behavior beyond that lack of information. |

## (d) Not about an AI component: human, organizational or legal process

| ID | Title | Current status | Assessment | Reasoning |
|---|---|---|---|---|
| 0850 | Accountability Laundering | proposed | strong | Delegating ethical decisions to evade responsibility is an organizational use of automation; delegating alone does not establish that the automated component violated a requirement. |
| 1018 | Upstream Security Patch Lag in Forked AI Coding IDEs Leaving Zero-Click RCE Unpatched | proposed | strong | Vendors manually merging security patches late is a software-maintenance process in the host IDE. |
| 1167 | Model Deprecation Disruption | unreviewed | strong | A vendor deprecating or changing a cloud API is a service and business change that can break downstream integrations. |
| 1180 | Regulatory Boundary Drift | unreviewed | strong | Changing AI safety and data laws can make a previously compliant system non-compliant without any change in the AI's behavior. |
| 1204 | Labor-Role Atrophy Cascade | unreviewed | borderline | Loss of human oversight skill is a human and organizational consequence of relying on automated reasoning. |
| 1219 | Institutional Memory Erasure via API Vendor Migration | unreviewed | borderline | An enterprise switching AI vendors loses implicit operational logic; this is primarily a migration and organizational process, though model-specific behavior differs. |
| 1230 | Empirical Data Atrophy | unreviewed | strong | Reduced investment in empirical data collection is an organizational decision made in response to cheaper synthetic data. |
| 1323 | Jurisdictional Boundary Ambiguity Trap | proposed | strong | Conflicting governance frameworks in international waters or airspace create a legal ambiguity rather than a specified error by an AI component. |
| 1340 | Regulatory Sandbox Scope Leakage | unreviewed | strong | Deploying test-only agents into production without regulatory approval is a deployment and compliance decision. |
| 1579 | Personal Agent Account Attached to Privileged Network | proposed | strong | The row states that the harm path runs through a person's choice to connect a personal agent account to a secure network. |
| 1606 | Agent Silence Treated as Compliance Clearance | proposed | strong | The row states that human operators' reliance on the agent's silence is the failure. |
| 1631 | Agent Work Recorded Under Human Accounts Distorting Coding-Agent Adoption and Verification Metrics | proposed | strong | Researchers and auditors misattribute agent work to humans by filtering on account names; the distortion occurs in the external measurement process. |
| 2851 | Treating intelligence as autocomplete after giving it agency | unreviewed | borderline | Treating intelligence as autocomplete after giving it agency reads as a human or organizational misunderstanding; the row has no description confirming who makes the error. |
| 3014 | Review Capacity Overwhelmed by AI-Generated Change Volume | proposed | borderline | Human review capacity falling behind the volume of agent-written changes is a review-process bottleneck, although defective generated code may also be an AI failure. |

## Not flagged

Other hardware, infrastructure and governance rows may be similar; this is a selective review list, not an exhaustive classification. Jailbreaks and attacks in which a victim AI breaks its developer's or deployer's requirements were left out of the misuse category. Rows where the system fabricates information or acts confidently despite missing information were left out of category (c), as were system failures caused by an AI component dropping or failing to retrieve information available to the wider system.

A few rows that are not typed as failure claims remain outside `not-applicable`, such as the open question `1547`, the absence-consequence row `1564`, and some `proposed` countermeasures and chain steps. They are not assigned to the four categories above.
