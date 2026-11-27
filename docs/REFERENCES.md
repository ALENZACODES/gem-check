# References

Published work behind Gem Check's checks and plans. Preprints are marked.

## The sensor
- Carney and Kumaran, Uncut Gem: An Open-Source Hackable Quantum Sensor, arXiv:2509.18329 (2025, preprint). https://arxiv.org/abs/2509.18329 The authors note that full characterization is still to be done.

## Physics used by the fit and the refusal rules
- Doherty et al., Physics Reports 528, 1 (2013). https://doi.org/10.1016/j.physrep.2013.02.001 NV ground state: zero field splitting near 2.87 GHz, strain splitting, about 28 MHz per mT. Basis of splitting = sqrt(z² + (2γB)²).
- Rondin et al., Reports on Progress in Physics 77, 056503 (2014). https://doi.org/10.1088/0034-4885/77/5/056503 Continuous wave ODMR magnetometry and its sensitivity.
- Schloss et al., Physical Review Applied 10, 034044 (2018). https://doi.org/10.1103/PhysRevApplied.10.034044 Four NV axes in one crystal; why Gem Check reports only the field along one axis.
- Acosta et al., Physical Review Letters 104, 070801 (2010). https://doi.org/10.1103/PhysRevLett.104.070801 Zero field splitting moves with temperature, about 74 kHz per kelvin; one reason for control runs.
- Dréau et al., Physical Review B 84, 195204 (2011). https://doi.org/10.1103/PhysRevB.84.195204 (arXiv:1108.0178) Light and microwave power broaden continuous wave ODMR lines; why records store both settings.
- Ito, Tsukamoto, Ogawa, Teraji, Sasaki, Kobayashi, Journal of the Physical Society of Japan 92, 084701 (2023). https://doi.org/10.7566/JPSJ.92.084701 (arXiv:2307.04414) ODMR splitting falls as optical power rises, then levels off; why light power is recorded and held fixed.
- Mittiga et al., Physical Review Letters 121, 246402 (2018). https://doi.org/10.1103/PhysRevLett.121.246402 (arXiv:1809.01668) Local electric fields from charges shape the zero field spectrum of NV ensembles; why z is measured, not assumed.
- Dolde et al., Nature Physics 7, 459 (2011). https://doi.org/10.1038/nphys1969 (arXiv:1103.3432) NV spins respond to electric fields as well as magnetic fields.
- Doherty et al., New Journal of Physics 16, 063067 (2014). https://doi.org/10.1088/1367-2630/16/6/063067 (arXiv:1402.4789) NV orientation in the lattice; why the axis is an assumption.
- Barry et al., Reviews of Modern Physics 92, 015004 (2020). https://doi.org/10.1103/RevModPhys.92.015004 Ensemble NV magnetometers and what limits them.
- Lönard, Cardoso Barbosa, Johansson, Gutsche, Widera, Physical Review Research 8, 013054 (2026). https://doi.org/10.1103/28t7-7gcn (preprint arXiv:2504.20750, https://arxiv.org/abs/2504.20750) Accuracy, not only precision, of fields computed from resonance frequencies.
- Childress, Halde, Johnson et al., PRX Quantum 6, 040364 (2025). https://doi.org/10.1103/zcdm-5qq3 Bias field free operation of NV ensembles for accurate vector magnetometry.

- Zikmund et al., IEEE Transactions on Instrumentation and Measurement 64, 1242 (2015). https://doi.org/10.1109/TIM.2015.2395531 (arXiv:1909.09477) A method for calibrating a magnetometer against reference fields.

## Low cost and teaching builds
- Williams et al., American Journal of Physics 94(6), 489 to 493 (2026). https://doi.org/10.1119/5.0295777 (preprint arXiv:2512.03106, https://arxiv.org/abs/2512.03106). LED based diamond magnetometer for teaching labs.
- Zhang et al., American Journal of Physics 86, 225 (2018). https://doi.org/10.1119/1.5023389
- Stegemann et al., European Journal of Physics 44, 035402 (2023). https://doi.org/10.1088/1361-6404/acbe7c Low cost build; measured a no magnet splitting of about 20 MHz in a microdiamond.
- Zheng et al., Physical Review Applied 11, 064068 (2019). https://doi.org/10.1103/PhysRevApplied.11.064068 Zero field magnetometry with NV ensembles.
- Haverkamp et al., EPJ Quantum Technology 12, 27 (2025). https://doi.org/10.1140/epjqt/s40507-025-00326-5

## Signal processing
- Binder et al., Qudi, SoftwareX 6, 85 (2017). https://doi.org/10.1016/j.softx.2017.02.001
- Homrighausen et al., Sensors 23, 1119 (2023). https://doi.org/10.3390/s23031119 A small network on an ESP32 reads field magnitude from ODMR spectra; its data are not public (the paper says they may be obtained from the authors on request).
- Yao et al., arXiv:2603.14728 (2026, preprint). https://arxiv.org/abs/2603.14728 Convolutional network inference for ODMR at low signal to noise.

## Where the field is going
- Cheng et al., Physical Review X 15, 031014 (2025). https://doi.org/10.1103/t8fz-3tzs
- Cambria et al., Physical Review X 15, 031015 (2025). https://doi.org/10.1103/jdzq-jbfz
- Scholten et al., Journal of Applied Physics 130, 150902 (2021). https://doi.org/10.1063/5.0066733
- Aslam et al., Nature Reviews Physics 5, 157 (2023). https://doi.org/10.1038/s42254-023-00558-3
