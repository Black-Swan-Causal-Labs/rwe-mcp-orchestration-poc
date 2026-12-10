# DAG Studio — generated from canvas
# Edit this code and click Run → Canvas to push changes back to the canvas.
library(dagitty)
dag <- dagitty('
  dag {
    SGLT2i_Empa [exposure]
    UTI_1y [outcome]
    BMI [latent]
    Lifestyle [latent]
    SES [latent]
    Hygiene [latent]
    Age
    Sex
    CalendarYear
    DiabetesDuration
    DiabetesComplications
    GlucoseLoweringTx
    HbA1c
    eGFR
    PriorUrogenitalInfection
    UrogenitalPathology_Surgery
    Comorbidities
    Comedications
    Frailty_HealthcareUse
    Obesity_dx
    Glycosuria
    Discontinuation_Switch
    Death
    Age -> SGLT2i_Empa
    Age -> UTI_1y
    Sex -> SGLT2i_Empa
    Sex -> UTI_1y
    CalendarYear -> SGLT2i_Empa
    CalendarYear -> UTI_1y
    DiabetesDuration -> SGLT2i_Empa
    DiabetesDuration -> UTI_1y
    DiabetesComplications -> SGLT2i_Empa
    DiabetesComplications -> UTI_1y
    GlucoseLoweringTx -> SGLT2i_Empa
    GlucoseLoweringTx -> UTI_1y
    HbA1c -> SGLT2i_Empa
    HbA1c -> UTI_1y
    eGFR -> SGLT2i_Empa
    eGFR -> UTI_1y
    PriorUrogenitalInfection -> SGLT2i_Empa
    PriorUrogenitalInfection -> UTI_1y
    UrogenitalPathology_Surgery -> SGLT2i_Empa
    UrogenitalPathology_Surgery -> UTI_1y
    Comorbidities -> SGLT2i_Empa
    Comorbidities -> UTI_1y
    Comedications -> SGLT2i_Empa
    Comedications -> UTI_1y
    Frailty_HealthcareUse -> SGLT2i_Empa
    Frailty_HealthcareUse -> UTI_1y
    Obesity_dx -> SGLT2i_Empa
    Obesity_dx -> UTI_1y
    SGLT2i_Empa -> UTI_1y
    Age -> DiabetesDuration
    Age -> Comorbidities
    Age -> Frailty_HealthcareUse
    Age -> eGFR
    Age -> UrogenitalPathology_Surgery
    Sex -> UrogenitalPathology_Surgery
    Sex -> PriorUrogenitalInfection
    DiabetesDuration -> DiabetesComplications
    DiabetesDuration -> GlucoseLoweringTx
    DiabetesComplications -> eGFR
    HbA1c -> GlucoseLoweringTx
    Comorbidities -> Comedications
    Comorbidities -> Frailty_HealthcareUse
    CalendarYear -> GlucoseLoweringTx
    UrogenitalPathology_Surgery -> PriorUrogenitalInfection
    BMI -> Obesity_dx
    BMI -> HbA1c
    BMI -> Comorbidities
    BMI -> UTI_1y
    Lifestyle -> BMI
    Lifestyle -> Comorbidities
    Lifestyle -> UTI_1y
    SES -> Lifestyle
    SES -> Hygiene
    SES -> Comorbidities
    SES -> Frailty_HealthcareUse
    Hygiene -> UTI_1y
    SGLT2i_Empa -> Glycosuria
    Glycosuria -> UTI_1y
    SGLT2i_Empa -> Discontinuation_Switch
    Discontinuation_Switch -> UTI_1y
    SGLT2i_Empa -> Death
    Death -> UTI_1y
    Age -> Death
    Comorbidities -> Death
    Frailty_HealthcareUse -> Death
  }
')

# ─── Optional: render locally ───────────────────────────────────────────
# Layout coordinates mirroring the DAG Studio canvas:
# coordinates(dag) <- list(
#   x = c(SGLT2i_Empa = 0, UTI_1y = 0, BMI = 0, Lifestyle = 0, SES = 0, Hygiene = 0, Age = 0, Sex = 0, CalendarYear = 0, DiabetesDuration = 0, DiabetesComplications = 0, GlucoseLoweringTx = 0, HbA1c = 0, eGFR = 0, PriorUrogenitalInfection = 0, UrogenitalPathology_Surgery = 0, Comorbidities = 0, Comedications = 0, Frailty_HealthcareUse = 0, Obesity_dx = 0, Glycosuria = 0, Discontinuation_Switch = 0, Death = 0),
#   y = c(SGLT2i_Empa = 0, UTI_1y = 0, BMI = 0, Lifestyle = 0, SES = 0, Hygiene = 0, Age = 0, Sex = 0, CalendarYear = 0, DiabetesDuration = 0, DiabetesComplications = 0, GlucoseLoweringTx = 0, HbA1c = 0, eGFR = 0, PriorUrogenitalInfection = 0, UrogenitalPathology_Surgery = 0, Comorbidities = 0, Comedications = 0, Frailty_HealthcareUse = 0, Obesity_dx = 0, Glycosuria = 0, Discontinuation_Switch = 0, Death = 0)
# )
#
# # Recommended — ggdag gives readable, publication-quality defaults:
# # install.packages(c('ggdag', 'ggplot2'))  # first time only
# # library(ggdag); library(ggplot2)
# # ggdag(dag, node_size = 20) + theme_dag()
#
# # Alternate — dagitty's base plot, forced to be readable (white fill,
# # black labels) since some dagitty versions default to unreadable styling:
# # op <- par(mar = c(1, 1, 1, 1), bg = 'white')
# # plot(dag, show.coefficients = FALSE)
# # # If nodes still render as dark filled circles, overlay readable labels:
# # co <- coordinates(dag)
# # points(co$x, co$y, pch = 21, bg = 'white', col = 'black', cex = 4)
# # text(co$x, co$y, labels = names(co$x), col = 'black', cex = 0.9)
# # par(op)
