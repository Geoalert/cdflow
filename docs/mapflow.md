# cdflow with Mapflow

Mapflow is optional. It helps at three steps.

1. **Imagery.** Upload both dates to *My imagery* (or use Geoalert and commercial imagery, or a custom XYZ link). With the Mapflow MCP connected to your AI assistant, `list-mosaics` and `upload-image` do this from chat.
2. **Candidates.** Create one Mapflow project and run one processing per date with the same model (for example Buildings). Both results sit on one map. Export each as GeoJSON and run `cdflow diff a.geojson b.geojson -o candidates.geojson`. For objects no model covers, use Mapflow Interactive (SAM3 text prompts or few-shot examples) on each date.
3. **Pseudo-labels** (roadmap). VLMs connected in Mapflow suggest a class for each candidate, and labellers review instead of starting from scratch. Other models can be plugged in.

Training a change classifier on the merged labels and running it at scale as a Mapflow processing is on the roadmap.
