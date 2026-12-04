"""Build and execute a notebook against the already-generated aggregate artifacts."""
from pathlib import Path
import sys
import nbformat as nbf
from nbclient import NotebookClient


def build(root):
    cells = []
    md=lambda text:cells.append(nbf.v4.new_markdown_cell(text))
    code=lambda text:cells.append(nbf.v4.new_code_cell(text))
    md('# CommerceIQ DR — análisis completo\n\n**Fuente real: Olist, Brasil. Santo Domingo es un escenario simulado.**\n\nDecisión: ¿qué categorías merecen revisión comercial u operativa según ventas, evolución y experiencia? No se calcula rentabilidad sin costos. Este notebook lee resultados reproducidos desde CSV originales por `scripts/run_project.py`; el pipeline y modelo están en `src/pipeline.py`.')
    code('from pathlib import Path\nimport json\nimport pandas as pd\nfrom IPython.display import display, Image\nROOT = Path.cwd()\nif not (ROOT / "reports").exists():\n    ROOT = ROOT.parent\nREPORTS = ROOT / "reports"\npd.set_option("display.max_columns", 20)\nkpis = json.loads((REPORTS / "kpis.json").read_text())\npd.Series(kpis)')
    md('## 1. Calidad y trazabilidad\nClaves únicas, relaciones, nulos y fechas se revisan antes de unir. Los importes se agregan en centavos enteros; pagos y reseñas no multiplican artículos. ZIP geográfico no es único y no se une directamente. Los datos originales permanecen intactos.')
    code('quality = json.loads((REPORTS / "data_quality.json").read_text())\ndisplay(pd.DataFrame([{ "tabla": k, "filas": v["rows"], "duplicados_exactos": v["exact_duplicates"]} for k,v in quality["files"].items()]))\ndisplay(pd.Series(quality["orphan_keys"], name="claves_huerfanas"))\ndisplay(pd.Series({k:v for k,v in quality.items() if k not in ["files","orphan_keys","source_country","orders_by_status"]}))')
    md('## 2. Alcance temporal\nVentana provisional: compras febrero de 2017–julio de 2018. Los extremos del dataset tienen cobertura irregular; esta exclusión no prueba integridad del intervalo restante. Los rankings históricos completos usados en ejercicios anteriores se conservan separados. La selección por estado final delivered excluye cancelados y puede sesgar períodos recientes.')
    code('monthly = pd.read_csv(REPORTS / "monthly.csv")\ndisplay(monthly)\ndisplay(Image(filename=str(REPORTS / "monthly_value.png")))')
    md('## 3. Valor, volumen y mezcla\nCategoría líder en unidades no equivale a líder en valor ni beneficio. Promedio por artículo no es ticket por pedido. Categoría desconocida se conserva y forma parte del denominador.')
    code('categories = pd.read_csv(REPORTS / "categories.csv")\ndisplay(categories[["category","units","value_brl","share_pct","avg_item_brl"]].head(15))\nassert categories.units.sum() == kpis["units"]\nassert abs(categories.value_brl.sum() - kpis["value_brl"]) < 0.01\nassert abs(categories.share_pct.sum() - 100) < 1e-8\ndisplay(Image(filename=str(REPORTS / "category_value.png")))')
    md('## 4. Evolución comparable\nEl crecimiento por categoría compara febrero–julio de 2018 contra los mismos meses de 2017. No se comparan años con distinta cantidad de meses. Una base pequeña amplifica porcentajes; base cero produce NA. El crecimiento observado no demuestra demanda futura ni efectos de marketing.')
    code('display(categories[["category","value_brl","growth_feb_jul_pct","orders"]].head(15))')
    md('## 5. Entregas y satisfacción\nRetraso: entrega real posterior al día calendario prometido. Fechas faltantes o imposibles se excluyen del denominador y se documentan. Una reseña por pedido: última respuesta/creación, desempates determinísticos. Los pedidos mixtos cuentan una vez dentro de cada categoría, por eso no se deben sumar sus conteos entre categorías.')
    code('display(pd.read_csv(REPORTS / "satisfaction.csv"))\ndisplay(categories[["category","orders","eligible_orders","late_pct","review_mean","review_coverage_pct","screen"]].head(15))\ndisplay(Image(filename=str(REPORTS / "delivery_reviews.png")))')
    md('## 6. Clientes y cohortes\nSe identifica persona con customer_unique_id. La primera compra es observada, no de por vida. Recompra a 90 días usa ventanas completas; NA en cohortes representa tiempo no observado, no ausencia de recompra.')
    code('print("Recompra a 90 días (%):", round(kpis["repeat90_pct"], 2))\ncohorts = pd.read_csv(REPORTS / "cohorts.csv")\ndisplay(cohorts.pivot(index="cohort", columns="age_month", values="retention_pct"))')
    md('## 7. ML experimental\nPredicción al aprobar. Regresión logística y referencia constante. Train: feb–dic 2017; validación: ene–mar 2018; test: abr–jul 2018, por aprobación. Solo etiquetas maduradas antes del siguiente corte se usan en train/validación. Se excluyen entrega real, reseñas y promesa como predictores. Las características estáticas de checkout se asumen disponibles y requieren auditoría del sistema real. El umbral se elige en validación con límite hipotético de 20% de alertas. No se usa test para ajustarlo.')
    code('model = json.loads((REPORTS / "model_metrics.json").read_text())\ndisplay(pd.DataFrame({k:model[k] for k in ["validation","test","baseline_test"]}).drop(index="confusion_matrix_tn_fp_fn_tp"))\nprint("Matriz test [TN, FP, FN, TP]:", model["test"]["confusion_matrix_tn_fp_fn_tp"])\nprint("Umbral:", model["threshold_validation"])\ndisplay(Image(filename=str(REPORTS / "model_calibration.png")))\ndisplay(pd.DataFrame(model["test_by_state"]).sort_values("n", ascending=False))')
    md('## 8. Recomendación y límites\nLas etiquetas son una regla exploratoria transparente (volumen mínimo, participación >=2%, comparación operativa con promedio global); no un modelo de rentabilidad. Investigar candidatas, operación y costos antes de invertir. La asociación retraso–reseña no demuestra causalidad. No aplicar resultados geográficos de Brasil a RD.')
    code('display(categories[["category","screen","share_pct","late_pct","review_mean","growth_feb_jul_pct"]].head(15))\nprint((REPORTS / "informe_ejecutivo.md").read_text())')
    nb=nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'}})
    client=NotebookClient(nb,timeout=180,kernel_name='python3',resources={'metadata':{'path':str(root)}})
    # Use this exact interpreter rather than a global kernel from another environment.
    from jupyter_client import KernelManager
    km=KernelManager(kernel_name='python3')
    km.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
    client.km=km
    client.execute()
    (root/'notebooks').mkdir(exist_ok=True)
    nbf.write(nb,root/'notebooks/commerceiq_analysis.ipynb')
    from nbconvert import HTMLExporter
    exporter=HTMLExporter()
    body,_=exporter.from_notebook_node(nb)
    (root/'reports/notebook.html').write_text(body)
    print('Notebook ejecutado sin errores y exportado a HTML.')
