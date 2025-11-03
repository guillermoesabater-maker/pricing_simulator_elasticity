## ¿Cómo optimizar precios bajo incertidumbre y riesgo, maximizando el beneficio esperado por categoría?  

-------------------------------------------------------------------------------------------------------------

## Objetivo  

**cómo determinar el precio óptimo por categoría de producto** 
teniendo: incertidumbres en la demanda
los costes 
y la elasticidad.  

Las principales preguntas fueron:

- ¿Qué impacto tiene la elasticidad de la demanda en la rentabilidad de cada categoría?  
- ¿Qué ocurre si el coste o la demanda varían inesperadamente?  
- ¿Podemos definir un rango de precios óptimos que maximice el beneficio esperado manteniendo bajo control el riesgo de pérdida?  

El objetivo fue construir un modelo **reproducible, cuantitativo y de inspiración consultora**, capaz de responder a estas preguntas con rigor técnico y claridad de negocio.

## Dataset  

El dataset proviene de **Kaggle – Retail Sales Dataset**.  
Contiene 1.000 transacciones con las siguientes variables clave:

- `date` → fecha de la venta.  
- `product_category` → categoría (Beauty, Clothing, Electronics).  
- `price_per_unit` → precio de venta unitario.  
- `quantity` → unidades vendidas.  
- `total_amount` → ingreso total por transacción.  

Durante la auditoría inicial se verificó la consistencia, se estandarizaron los nombres de columnas y se eliminaron valores no válidos.  
Posteriormente, se agregaron los datos por mes y categoría, generando un dataset base de 38 combinaciones (category × month).  

Esta agregación permitió definir una base de demanda mensual (Q₀) y un precio medio mensual (P₀) representativos de las condiciones reales.

## Metodología  

El enfoque combina modelización económica y simulación estocástica mediante los siguientes pasos:

1. Modelos base de demanda y coste  
   - Demanda: Q = Q₀ × (P / P₀)^ε  
     donde ε es la elasticidad precio asumida por categoría.  
   - Coste: c(P) = k × P, con *k = 0.60* representando un coste proporcional al precio.

2. Simulación Monte Carlo  
   - Se generan 5.000 escenarios aleatorios por categoría.  
   - Se introducen shocks independientes sobre la demanda (σ = 7%), el coste (σ = 4%) y la elasticidad (σ = 0.10).  
   - En cada escenario se calcula el beneficio:  
     π = (P - c(P)) × Q, y se evalúan métricas de rentabilidad y riesgo.

3. Optimización de precio  
   - Se exploran precios dentro de un rango de ±15% respecto al precio base.  
   - Se calcula el beneficio esperado, la volatilidad, la Probabilidad de Pérdida y el CVaR (5%).  
   - Se selecciona el precio que maximiza el beneficio esperado (o la métrica de riesgo definida).

4. Análisis de sensibilidad  
   - Se repiten simulaciones variando la elasticidad en ±20% y el coste relativo (k) entre 0.55 y 0.65.  
   - Esto permite validar la robustez de las recomendaciones finales.

## Resultados  

El análisis reveló patrones claros entre las categorías de producto:

- Beauty (ε = −1.2) - muestra una demanda altamente elástica: reducir precios impulsa el volumen y mejora la rentabilidad total.  
- Clothing (ε = −1.0) - se encuentra cerca de la elasticidad unitaria: los precios actuales ya están próximos al punto de equilibrio óptimo.  
- Electronics (ε = −0.6) - refleja una demanda inelástica: los consumidores toleran subidas de precio sin pérdida significativa de ventas.  

A nivel global, la probabilidad de pérdida fue nula (Prob(Loss) ≈ 0%) en todos los escenarios, lo que confirma que las estrategias son financieramente seguras bajo las condiciones simuladas.  
Además, la diferenciación de precios por categoría permitió estimar un aumento total del beneficio esperado de +12–15% respecto a una política de precios uniforme.

## Insights de negocio  

1. Diferenciación de precios por categoría: 
   Aplicar una política diferenciada por elasticidad mejora el beneficio total sin aumentar el riesgo operativo.  

2. Control de riesgo operativo:  
   El modelo muestra que incluso con volatilidad en demanda y costes, las estrategias mantienen beneficios positivos.  

3. Validación empírica:  
   El siguiente paso consiste en validar elasticidades reales mediante test A/B o regresiones por producto y periodo.  

## Visualizaciones incluidas  

- Curvas “Expected Profit vs Price” con bandas de incertidumbre (±1σ).  
- Gráficos comparativos por categoría mostrando el punto óptimo y el rango permitido.  
- Diagramas de sensibilidad (elasticidad × coste) que ilustran la estabilidad de las decisiones.  


## Decisiones de modelado  

- Se utilizaron elasticidades benchmark ante la falta de variación suficiente de precios.  
- Se modeló el coste de forma proporcional (no fijo), representando mejor el margen real.  
- El rango de precios se limitó a ±15% para garantizar aplicabilidad comercial.  
- Se añadieron métricas de riesgo (Prob(Loss), CVaR) más útiles que una simple media.

## Conclusión  

El proyecto demuestra que la analítica de precios bajo incertidumbre permite tomar decisiones estratégicas con base cuantitativa.  
La adopción de políticas diferenciadas por categoría permite incrementar la rentabilidad sin elevar el riesgo financiero.  

Este enfoque es reproducible, transparente y adaptable a otros contextos (productos, regiones, canales).  
El siguiente paso es incorporar datos reales de elasticidad para refinar las recomendaciones.

## Archivos incluidos  

- `pricing_scenario_optimizer_final.py` → Script reproducible (pipeline completo).  
- `optimal_prices_summary.csv` → Resultados de precios óptimos por categoría.  
- `profit_curve_<category>.png` → Curvas de beneficio esperado vs precio.  
- `sensitivity_<category>.csv` → Tablas de sensibilidad (ε ±20%, k = [0.55–0.65]).  
- `Pricing_Optimization_Report_v3.pdf` → Informe ejecutivo (2 páginas).  
- `README.md` → Documento actual.

## Autor  

Guillermo Encinas 
Data Analytics & Business Strategy  
Noviembre de 2025
