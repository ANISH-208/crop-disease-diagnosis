import { useState } from "react";
import { API_URL, fetchSamplePrediction } from "../services/api";

const copy = {
  en: {
    title: "Try a sample leaf",
    description: "Run the model on one built-in PlantVillage image. This portfolio demo does not check your own photos or give crop advice.",
    run: "Run sample", running: "Running the model…", expected: "Dataset label", predicted: "Model prediction",
    error: "The sample could not run. Try again in a moment.", alt: "Tomato leaf from the PlantVillage dataset",
  },
  hi: {
    title: "नमूना पत्ती आज़माएँ",
    description: "PlantVillage की एक नमूना तस्वीर पर मॉडल चलाएँ। यह डेमो आपकी तस्वीरों की जाँच या फसल संबंधी सलाह नहीं देता।",
    run: "नमूना जाँचें", running: "मॉडल चल रहा है…", expected: "डेटासेट का लेबल", predicted: "मॉडल का अनुमान",
    error: "नमूना जाँचा नहीं जा सका। थोड़ी देर बाद फिर कोशिश करें।", alt: "PlantVillage डेटासेट से टमाटर की पत्ती",
  },
};

export default function SampleDemo({ language }) {
  const text = copy[language] || copy.en;
  const [state, setState] = useState({ loading: false, result: null, error: false });

  async function run() {
    setState({ loading: true, result: null, error: false });
    try {
      const result = await fetchSamplePrediction();
      setState({ loading: false, result, error: false });
    } catch {
      setState({ loading: false, result: null, error: true });
    }
  }

  return <section className="content-card" aria-labelledby="sample-demo-title">
    <h2 id="sample-demo-title">{text.title}</h2>
    <p>{text.description}</p>
    <img src={`${API_URL}/demo/image`} loading="lazy" alt={text.alt} width="128" height="128" />
    <p><button className="button button-secondary" onClick={run} disabled={state.loading}>
      {state.loading ? text.running : text.run}
    </button></p>
    <div aria-live="polite">
      {state.error && <p role="alert">{text.error}</p>}
      {state.result && <p><strong>{text.predicted}:</strong> {state.result.predicted_label}<br />
        <strong>{text.expected}:</strong> {state.result.expected_label}</p>}
    </div>
    <small><a href="https://huggingface.co/datasets/mohanty/PlantVillage">PlantVillage</a> · <a href="https://creativecommons.org/licenses/by-sa/3.0/">CC BY-SA 3.0</a></small>
  </section>;
}
