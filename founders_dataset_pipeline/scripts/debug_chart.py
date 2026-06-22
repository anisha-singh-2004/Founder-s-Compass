import pandas as pd
import plotly.graph_objects as go
import os

OUTPUT_DIR = "evaluation_reports"
CSV_PATH = os.path.join(OUTPUT_DIR, "comprehensive_evaluation_report.csv")
CHART_PATH = os.path.join(OUTPUT_DIR, "radar_chart.png")

def generate_chart():
    print(f"📂 Reading {CSV_PATH}...")
    try:
        df = pd.read_csv(CSV_PATH)
    except Exception as e:
        print(f"❌ Error reading CSV: {e}")
        return

    # Calculate Averages
    metrics = {
        "ROUGE-1": df["rouge1"].mean(),
        "ROUGE-L": df["rougeL"].mean(),
        "BLEU": df["bleu"].mean(),
        "Faithfulness": df["faithfulness"].mean(),
        "Relevance": df["answer_relevance"].mean()
    }

    print("\n📊 Average Metrics:")
    for k, v in metrics.items():
        print(f"  - {k}: {v:.4f}")

    # Generate Chart
    print("\n📈 Generating Radar Chart...")
    categories = list(metrics.keys())
    values = list(metrics.values())
    
    # Close the loop for radar chart
    categories.append(categories[0])
    values.append(values[0])

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        name='Founders Compass'
    ))
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 1]
            )
        ),
        showlegend=True,
        title="Model Evaluation Metrics"
    )
    
    fig.write_image(CHART_PATH)
    print(f"✅ Saved chart to {CHART_PATH}")

if __name__ == "__main__":
    generate_chart()
