# Project Charter — CommerceIQ DR

**Role simulation:** Data Analyst working for an e-commerce operations and commercial team.
**Dataset:** Olist Brazilian E-Commerce Public Dataset (historical, 2016–2018; ~100k orders).
**Audience:** Head of Operations, Commercial Manager, Customer Experience lead.

## Decisión principal acordada — 12 de noviembre de 2026

CommerceIQ DR es una empresa ficticia con un catálogo de múltiples categorías que necesita decidir dónde concentrar sus esfuerzos comerciales y qué categorías requieren revisión operativa antes de impulsar sus ventas.

**Pregunta central:** ¿Qué categorías debería priorizar la empresa, considerando sus ventas, su evolución y la experiencia de entrega al cliente?

### Evidencia para apoyar la decisión

- Peso comercial: unidades, valor de artículos en BRL y participación por categoría, con pedidos entregados como población comercial inicial.
- Evolución: comportamiento mensual y estabilidad; comparar períodos completos y advertir cambios de cobertura del dataset. Crecimiento observado no equivale a demanda futura demostrada.
- Experiencia de entrega: proporción de retrasos y calificaciones, mostrando volumen de pedidos y cobertura de fechas/reseñas. Las métricas por categoría usarán pedidos distintos que contengan esa categoría; un pedido puede aparecer en varias categorías, por lo que esos conteos no se suman como total global.

### Resultado esperado

Una recomendación argumentada de categorías para priorizar comercialmente, categorías que requieren investigar su operación y categorías con evidencia insuficiente. No se fijan pesos, puntuaciones ni umbrales antes de revisar distribución y calidad de datos. Un ranking de productos será un ejercicio auxiliar, no el objetivo del proyecto.

### Límites y procedencia

Los datos observados son de Olist en Brasil; Santo Domingo es exclusivamente el escenario empresarial simulado. No se trasladarán ciudades, coordenadas, importes ni resultados brasileños a República Dominicana. Las recomendaciones basadas en Olist son demostrativas y requieren datos locales para aplicarse a Santo Domingo.

No se determinará rentabilidad sin costos y márgenes, ni se recomendará abandonar categorías pequeñas automáticamente. Tampoco se atribuirán causalmente los retrasos a una categoría: podrían estar asociados con vendedores, ubicación, mezcla de pedidos u otros factores. Recompra y ML quedan como ampliaciones posteriores a esta primera decisión.

## Business problem
Business stakeholders need trustworthy answers about the order funnel after purchase, sales volume, delivery outcomes, customer repeat purchase and satisfaction. They also want early warnings for orders at risk of late delivery.

## Decisions to support
1. Which product categories, seller groups and periods account for the largest order-value volume?
2. Where are delivery promises most frequently missed, and what factors coincide with delays?
3. How does review score vary with delivery performance?
4. What proportion of distinct customers return and how do historical customer cohorts evolve?
5. Can a time-aware model identify late-delivery risk using only data available at a clearly stated prediction point?

## In scope
- Audit 9 raw CSV tables, primary/foreign keys, duplicates, missing values and plausible timestamps.
- Store and query data in Microsoft SQL Server 2022 (Docker), using T-SQL from VS Code. Decision updated on 12 November 2026 to reuse the existing environment.
- Build documented, tested SQL models at order and order-item grain.
- Use Python for profiling, EDA and statistical checks.
- Create an executive dashboard in Tableau Public, respecting privacy limits of publicly shared data.
- Train a baseline and one or more classification models; evaluate against a temporal holdout and report model limitations.
- Write a concise executive memo and reproducible setup guide.

## Out of scope
- Actual profit/margin (no full cost data); customer acquisition cost, conversion rate, website funnel (no visitors/sessions).
- Causal claims without a credible causal design.
- Production real-time streaming, deployment to an employer's infrastructure, or forecasts framed as current business results.
- Claiming actual monetary savings without explicit assumptions and validation.

## Working principles
- Define source-of-truth metrics before dashboarding.
- Preserve source files unaltered locally; never commit credentials.
- Prevent one-to-many join double-counting (order payments, items, reviews).
- Distinguish historical observation from predictive estimates and assumptions.
- Keep each phase reproducible and version controlled.

## Phase 1 definition of done
- Charter accepted, five business questions prioritized.
- KPI definitions reviewed and marked provisional until raw-data profiling.
- Mac audit complete; only necessary tools installed afterward.
- Repository initialized with clean .gitignore and first commit.
