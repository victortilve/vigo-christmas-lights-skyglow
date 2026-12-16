# Publishing the repository on Zenodo

Checklist, in this order:

1. **Check what will become public.** Everything tracked in git becomes public, including the
   history. Not tracked (by `.gitignore`): MeteoGalicia CSVs, `data/graph`, `data/tables`,
   Ricardo Lago's photographs and the Word/PDF builds of the article. Never add them.
2. **Licences.** Code: MIT (`LICENSE`). Text, figures and RDF graph: CC BY 4.0 (stated in the
   README). Map geometries keep their own licences: IGN/CNIG (CC BY 4.0) and OpenStreetMap (ODbL).
3. **Metadata.** `.zenodo.json` (title, creator with ORCID, keywords, licence, link to the TFM DOI)
   and `CITATION.cff` are read by Zenodo and GitHub.
4. **Make the repository public** on GitHub: Settings → General → Danger zone → Change visibility.
5. **Connect Zenodo**: log in at https://zenodo.org with GitHub, open *Account → GitHub*, and switch
   on `victortilve/vigo-christmas-lights-skyglow`.
6. **Create a release** on GitHub (for example tag `v1.0.0`, title "Version submitted to Lighting
   Research & Technology"). Zenodo archives the release automatically and assigns a DOI.
7. **Copy the DOI** into the Data availability statement of the article and into the README badge,
   then rebuild the Word file before submission.
