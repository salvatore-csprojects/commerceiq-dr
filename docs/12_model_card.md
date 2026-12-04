# Model card — retrasos de entrega

Estado: experimento evaluado, no apto para producción. Fuente histórica: Olist, Brasil. Sin validación en RD.

Objetivo: entre pedidos que finalmente se entregan y tienen fechas válidas, predecir al aprobar si la entrega real ocurrirá después del día calendario prometido. No predice cancelaciones, entregas fallidas ni causalidad.

Variables: valor de artículos, flete, cantidad de artículos, vendedores distintos, horas compra→aprobación, hora/día/mes de compra, estado del cliente y categoría principal por valor. En empate, categoría lexical. Se asume que atributos de checkout están disponibles al aprobar; verificarlo antes de aplicación real. Se excluyen estados posteriores, fechas reales de envío/entrega, reseñas y promesa como predictor. Las fechas reales solo se usan para etiquetas y control de elegibilidad/maduración.

Separación por aprobación: train feb–dic 2017; validación ene–mar 2018; test abr–jul 2018. Train y validación requieren entrega observada antes del siguiente corte; esto introduce selección hacia etiquetas de maduración rápida, que se reconoce como límite. Se excluyen aprobaciones anteriores a compra y eventos logísticos anteriores al instante de predicción. Preprocesamiento imputación/escalado/one-hot se ajusta solo con train.

Algoritmo: regresión logística sin class weighting; referencia DummyClassifier prior. Seed 42. Umbral elegido en validación maximizando F1 con tasa de alerta <=20%; es una capacidad hipotética, no acordada con una empresa. El conjunto test queda fuera del ajuste y no se modifica la política después de verlo.

Resultados exactos, tamaños, matriz [TN,FP,FN,TP], Brier, calibración y evaluación por estado: reports/model_metrics.json. AP significa average precision, no área trapezoidal de curva PR. ROC-AUC se informa como complemento y no sustituye precisión/recall ante desequilibrio.

Resultado test: AP 0.0718 frente a 0.0410; precisión 0.0716, recall 0.4589; F1 0.1239. Alertas 26.26%, superior a la capacidad hipotética de validación. No desplegar. Los falsos positivos dominan y los estados con pocas muestras tienen métricas inestables. No afirmar ahorro ni ROI. Requiere nuevos atributos disponibles al instante, costos de errores y validación temporal externa para continuar.

El archivo models/late_delivery.joblib contiene pipeline, features y umbral. No está en Git ni en el paquete público; se regenera. Nunca cargar un archivo joblib de procedencia no confiable.
