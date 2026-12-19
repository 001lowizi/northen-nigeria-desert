"""
Phase 06 - query 65: reference list for the manuscript (local only).

Every journal article entry was checked against its DOI record (OpenAlex /
Crossref, metadata cached in research/phase06/data/_reference_metadata.json);
report and dataset entries were checked against the publisher page. No
reference is included unless it is cited in the manuscript.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "research" / "phase06" / "manuscript" / "references.md"
OUT.parent.mkdir(parents=True, exist_ok=True)

REFS = [
    ("Anyamba & Tucker 2005", "Anyamba, A., & Tucker, C. J. (2005). Analysis of Sahelian vegetation dynamics using NOAA-AVHRR NDVI data from 1981–2003. Journal of Arid Environments, 63(3), 596–614. https://doi.org/10.1016/j.jaridenv.2005.03.007"),
    ("Bestelmeyer et al. 2015", "Bestelmeyer, B. T., Okin, G. S., Duniway, M. C., Archer, S. R., Sayre, N. F., Williamson, J. C., & Herrick, J. E. (2015). Desertification, land use, and the transformation of global drylands. Frontiers in Ecology and the Environment, 13(1), 28–36. https://doi.org/10.1890/140162"),
    ("Brandt et al. 2015", "Brandt, M., Mbow, C., Diouf, A. A., Verger, A., Samimi, C., & Fensholt, R. (2015). Ground- and satellite-based evidence of the biophysical mechanisms behind the greening Sahel. Global Change Biology, 21(4), 1610–1620. https://doi.org/10.1111/gcb.12807"),
    ("Breiman 2001", "Breiman, L. (2001). Random Forests. Machine Learning, 45(1), 5–32. https://doi.org/10.1023/A:1010933404324"),
    ("Brown et al. 2022", "Brown, C. F., Brumby, S. P., Guzder-Williams, B., Birch, T., Hyde, S. B., Mazzariello, J. C., et al. (2022). Dynamic World, near real-time global 10 m land use land cover mapping. Scientific Data, 9, 251. https://doi.org/10.1038/s41597-022-01307-4"),
    ("Congalton 1991", "Congalton, R. G. (1991). A review of assessing the accuracy of classifications of remotely sensed data. Remote Sensing of Environment, 37(1), 35–46. https://doi.org/10.1016/0034-4257(91)90048-B"),
    ("Dardel et al. 2014", "Dardel, C., Kergoat, L., Hiernaux, P., Mougin, E., Grippa, M., & Tucker, C. J. (2014). Re-greening Sahel: 30 years of remote sensing data and field observations (Mali, Niger). Remote Sensing of Environment, 140, 350–364. https://doi.org/10.1016/j.rse.2013.09.011"),
    ("Drusch et al. 2012", "Drusch, M., Del Bello, U., Carlier, S., Colin, O., Fernandez, V., Gascon, F., et al. (2012). Sentinel-2: ESA's Optical High-Resolution Mission for GMES Operational Services. Remote Sensing of Environment, 120, 25–36. https://doi.org/10.1016/j.rse.2011.11.026"),
    ("FAO 2025", "FAO. (2025). The Global Administrative Unit Layers (GAUL) 2024. Food and Agriculture Organization of the United Nations. https://doi.org/10.4060/cd4262en"),
    ("Farr et al. 2007", "Farr, T. G., Rosen, P. A., Caro, E., Crippen, R., Duren, R., Hensley, S., et al. (2007). The Shuttle Radar Topography Mission. Reviews of Geophysics, 45(2), RG2004. https://doi.org/10.1029/2005RG000183"),
    ("Fensholt et al. 2012", "Fensholt, R., Langanke, T., Rasmussen, K., Reenberg, A., Prince, S. D., Tucker, C., et al. (2012). Greenness in semi-arid areas across the globe 1981–2007 — an Earth Observing Satellite based analysis of trends and drivers. Remote Sensing of Environment, 121, 144–158. https://doi.org/10.1016/j.rse.2012.01.017"),
    ("Foody 2002", "Foody, G. M. (2002). Status of land cover classification accuracy assessment. Remote Sensing of Environment, 80(1), 185–201. https://doi.org/10.1016/S0034-4257(01)00295-4"),
    ("Foody 2010", "Foody, G. M. (2010). Assessing the accuracy of land cover change with imperfect ground reference data. Remote Sensing of Environment, 114(10), 2271–2285. https://doi.org/10.1016/j.rse.2010.05.003"),
    ("Funk et al. 2015", "Funk, C., Peterson, P., Landsfeld, M., Pedreros, D., Verdin, J., Shukla, S., et al. (2015). The climate hazards infrared precipitation with stations—a new environmental record for monitoring extremes. Scientific Data, 2, 150066. https://doi.org/10.1038/sdata.2015.66"),
    ("Gao et al. 2011", "Gao, H., Bohn, T. J., Podest, E., McDonald, K. C., & Lettenmaier, D. P. (2011). On the causes of the shrinking of Lake Chad. Environmental Research Letters, 6(3), 034021. https://doi.org/10.1088/1748-9326/6/3/034021"),
    ("Gorelick et al. 2017", "Gorelick, N., Hancher, M., Dixon, M., Ilyushchenko, S., Thau, D., & Moore, R. (2017). Google Earth Engine: Planetary-scale geospatial analysis for everyone. Remote Sensing of Environment, 202, 18–27. https://doi.org/10.1016/j.rse.2017.06.031"),
    ("Harris et al. 2020", "Harris, C. R., Millman, K. J., van der Walt, S. J., Gommers, R., Virtanen, P., Cournapeau, D., et al. (2020). Array programming with NumPy. Nature, 585(7825), 357–362. https://doi.org/10.1038/s41586-020-2649-2"),
    ("Herrmann et al. 2005", "Herrmann, S. M., Anyamba, A., & Tucker, C. J. (2005). Recent trends in vegetation dynamics in the African Sahel and their relationship to climate. Global Environmental Change, 15(4), 394–404. https://doi.org/10.1016/j.gloenvcha.2005.08.004"),
    ("Herrmann et al. 2020", "Herrmann, S. M., Brandt, M., Rasmussen, K., & Fensholt, R. (2020). Accelerating land cover change in West Africa over four decades as population pressure increased. Communications Earth & Environment, 1, 53. https://doi.org/10.1038/s43247-020-00053-y"),
    ("Higginbottom & Symeonakis 2014", "Higginbottom, T. P., & Symeonakis, E. (2014). Assessing land degradation and desertification using vegetation index data: Current frameworks and future directions. Remote Sensing, 6(10), 9552–9575. https://doi.org/10.3390/rs6109552"),
    ("Hunter 2007", "Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. Computing in Science & Engineering, 9(3), 90–95. https://doi.org/10.1109/MCSE.2007.55"),
    ("Lehner et al. 2008", "Lehner, B., Verdin, K., & Jarvis, A. (2008). New global hydrography derived from spaceborne elevation data. Eos, Transactions American Geophysical Union, 89(10), 93–94. https://doi.org/10.1029/2008EO100001"),
    ("Lehner & Grill 2013", "Lehner, B., & Grill, G. (2013). Global river hydrography and network routing: Baseline data and new approaches to study the world's large river systems. Hydrological Processes, 27(15), 2171–2186. https://doi.org/10.1002/hyp.9740"),
    ("Nicholson 2013", "Nicholson, S. E. (2013). The West African Sahel: A review of recent studies on the rainfall regime and its interannual variability. ISRN Meteorology, 2013, 453521. https://doi.org/10.1155/2013/453521"),
    ("Olofsson et al. 2013", "Olofsson, P., Foody, G. M., Stehman, S. V., & Woodcock, C. E. (2013). Making better use of accuracy data in land change studies: Estimating accuracy and area and quantifying uncertainty using stratified estimation. Remote Sensing of Environment, 129, 122–131. https://doi.org/10.1016/j.rse.2012.10.031"),
    ("Olofsson et al. 2014", "Olofsson, P., Foody, G. M., Herold, M., Stehman, S. V., Woodcock, C. E., & Wulder, M. A. (2014). Good practices for estimating area and assessing accuracy of land change. Remote Sensing of Environment, 148, 42–57. https://doi.org/10.1016/j.rse.2014.02.015"),
    ("Pasquarella et al. 2023", "Pasquarella, V. J., Brown, C. F., Czerwinski, W., & Rucklidge, W. J. (2023). Comprehensive quality assessment of optical satellite imagery using weakly supervised video learning. In Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR) Workshops (pp. 2125–2135). IEEE. https://doi.org/10.1109/CVPRW59228.2023.00206"),
    ("Pekel et al. 2016", "Pekel, J.-F., Cottam, A., Gorelick, N., & Belward, A. S. (2016). High-resolution mapping of global surface water and its long-term changes. Nature, 540(7633), 418–422. https://doi.org/10.1038/nature20584"),
    ("Pesaresi et al. 2024", "Pesaresi, M., Schiavina, M., Politis, P., Freire, S., Krasnodębska, K., Uhl, J., et al. (2024). Advances on the Global Human Settlement Layer by joint assessment of Earth Observation and population survey data. International Journal of Digital Earth, 17(1), 2390454. https://doi.org/10.1080/17538947.2024.2390454"),
    ("Pham-Duc et al. 2020", "Pham-Duc, B., Sylvestre, F., Papa, F., Frappart, F., Bouchez, C., & Crétaux, J.-F. (2020). The Lake Chad hydrology under current climate change. Scientific Reports, 10, 5498. https://doi.org/10.1038/s41598-020-62417-w"),
    ("Pontius & Millones 2011", "Pontius, R. G., Jr., & Millones, M. (2011). Death to Kappa: Birth of quantity disagreement and allocation disagreement for accuracy assessment. International Journal of Remote Sensing, 32(15), 4407–4429. https://doi.org/10.1080/01431161.2011.552923"),
    ("Prospero et al. 2002", "Prospero, J. M., Ginoux, P., Torres, O., Nicholson, S. E., & Gill, T. E. (2002). Environmental characterization of global sources of atmospheric soil dust identified with the Nimbus 7 Total Ozone Mapping Spectrometer (TOMS) absorbing aerosol product. Reviews of Geophysics, 40(1), 1002. https://doi.org/10.1029/2000RG000095"),
    ("Stehman 2009", "Stehman, S. V. (2009). Sampling designs for accuracy assessment of land cover. International Journal of Remote Sensing, 30(20), 5243–5272. https://doi.org/10.1080/01431160903131000"),
    ("Stehman & Foody 2019", "Stehman, S. V., & Foody, G. M. (2019). Key issues in rigorous accuracy assessment of land cover products. Remote Sensing of Environment, 231, 111199. https://doi.org/10.1016/j.rse.2019.05.018"),
    ("Tappan et al. 2016", "Tappan, G. G., Cushing, W. M., Cotillon, S. E., Hutchinson, J. A., Pengra, B., Alfari, I., Botoni, E., Soule, A., & Herrmann, S. M. (2016). Landscapes of West Africa: A window on a changing world. U.S. Geological Survey, Earth Resources Observation and Science Center. https://doi.org/10.5066/F7N014QZ"),
    ("UNCCD 2022", "UNCCD. (2022). Global Land Outlook, Second Edition: Land Restoration for Recovery and Resilience. United Nations Convention to Combat Desertification."),
    ("Veefkind et al. 2012", "Veefkind, J. P., Aben, I., McMullan, K., Förster, H., de Vries, J., Otter, G., et al. (2012). TROPOMI on the ESA Sentinel-5 Precursor: A GMES mission for global observations of the atmospheric composition for climate, air quality and ozone layer applications. Remote Sensing of Environment, 120, 70–83. https://doi.org/10.1016/j.rse.2011.09.027"),
    ("Venter et al. 2022", "Venter, Z. S., Barton, D. N., Chakraborty, T., Simensen, T., & Singh, G. (2022). Global 10 m land use land cover datasets: A comparison of Dynamic World, World Cover and Esri Land Cover. Remote Sensing, 14(16), 4101. https://doi.org/10.3390/rs14164101"),
    ("Wessels et al. 2012", "Wessels, K. J., van den Bergh, F., & Scholes, R. J. (2012). Limits to detectability of land degradation by trend analysis of vegetation index data. Remote Sensing of Environment, 125, 10–22. https://doi.org/10.1016/j.rse.2012.06.022"),
    ("Xu et al. 2024", "Xu, P., Tsendbazar, N.-E., Herold, M., de Bruin, S., Koopmans, M., Birch, T., et al. (2024). Comparative validation of recent 10 m-resolution global land cover maps. Remote Sensing of Environment, 311, 114316. https://doi.org/10.1016/j.rse.2024.114316"),
    ("Zanaga et al. 2021", "Zanaga, D., Van De Kerchove, R., De Keersmaecker, W., Souverijns, N., Brockmann, C., Quast, C., et al. (2021). ESA WorldCover 10 m 2020 v100 [Data set]. Zenodo. https://doi.org/10.5281/zenodo.5571936"),
    ("Zanaga et al. 2022", "Zanaga, D., Van De Kerchove, R., Daems, D., De Keersmaecker, W., Brockmann, C., Kirches, G., et al. (2022). ESA WorldCover 10 m 2021 v200 [Data set]. Zenodo. https://doi.org/10.5281/zenodo.7254221"),
]

header = """# References

Reference list for the Phase 06 manuscript. Entries are formatted in an
author–date (APA-like) style; journal-specific formatting is applied at
submission. All journal articles were verified against their DOI record and
all datasets/reports against the publisher or repository page. Sources cited
only as data providers in the Data and methods section (Esri World Imagery
Wayback, Vantor high-resolution imagery, Google Earth Engine) are credited in
the text and in the figure/table notes.
"""

lines = [header.strip(), ""]
for _, txt in REFS:
    lines.append(txt)
    lines.append("")

OUT.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")

# Also refresh the reference section of the manuscript so the two files cannot
# drift apart. The manuscript section starts at "## References" and is the final
# section of the file.
MS = ROOT / "research" / "phase06" / "manuscript" / "manuscript.md"
if MS.exists():
    text = MS.read_text(encoding="utf-8")
    marker = "\n## References\n"
    if marker in text:
        head = text.split(marker, 1)[0].rstrip()
        ref_block = "\n\n".join(txt for _, txt in REFS)
        MS.write_text(head + marker + "\n" + ref_block + "\n", encoding="utf-8")
        print(f"updated reference section in {MS.relative_to(ROOT)}")
    else:
        print("manuscript.md has no '## References' section; references.md only")

print(f"wrote {OUT.relative_to(ROOT)} ({len(REFS)} references)")
