castDataTypes <- function(df) {
  head(df)
  str(df)
  if ("bestand" %in% names(df)) df$bestand <- as.numeric(df$bestand)
  if ("praemie" %in% names(df)) df$praemie <- as.numeric(df$praemie)
  if ("betrag" %in% names(df)) df$betrag <- as.numeric(df$betrag)
  if ("kobe" %in% names(df)) df$kobe <- as.numeric(df$kobe)
  if ("netto" %in% names(df)) df$netto <- as.numeric(df$netto)
  if ("ra" %in% names(df)) df$ra <- as.numeric(df$ra)
  if ("belege" %in% names(df)) df$belege <- as.numeric(df$belege)
  if ("bestand" %in% names(df)) df$bestand[is.na(df$bestand)] <- 0
  if ("praemie" %in% names(df)) df$praemie[is.na(df$praemie)] <- 0
  if ("ra" %in% names(df)) df$ra[is.na(df$ra)] <- 0
  if ("mediflag" %in% names(df)) df$mediflag <- as.character(df$mediflag)
  if ("mediflag" %in% names(df)) df$mediflag[is.na(df$mediflag)] <- "n"
  if ("todesjahr" %in% names(df)) df$todesjahr[is.na(df$todesjahr)] <- "n"
  if ("vnr" %in% names(df)) df$vnr <- as.factor(df$vnr)
  if ("sex" %in% names(df)) df$sex <- as.factor(df$sex)
  if ("gebj" %in% names(df)) df$gebj <- as.factor(df$gebj)
  if ("ag" %in% names(df)) df$ag <- as.factor(df$ag)
  if ("agr" %in% names(df)) df$agr <- as.factor(df$agr)
  if ("spitalflag" %in% names(df)) df$spitalflag <- as.factor(df$spitalflag)
  if ("mediflag" %in% names(df)) df$mediflag <- as.factor(df$mediflag)
  if ("franchise" %in% names(df)) df$franchise <- as.factor(df$franchise)
  if ("model" %in% names(df)) df$model <- as.factor(df$model)
  if ("unfc" %in% names(df)) df$unfc <- as.factor(df$unfc)
  if ("behj" %in% names(df)) df$behj <- as.factor(df$behj)
  if ("abrj" %in% names(df)) df$abrj <- as.factor(df$abrj)
  if ("auft" %in% names(df)) df$auft <- as.factor(df$auft)
  if ("einjahr" %in% names(df)) df$einjahr <- as.factor(df$einjahr)
  if ("ausjahr" %in% names(df)) df$ausjahr <- as.factor(df$ausjahr)
  if ("todesjahr" %in% names(df)) df$todesjahr <- as.factor(df$todesjahr)
  
  return(df)
}

d.vrl <- read.csv2("daten/daten_vrl.csv", header = TRUE)

d.vrl <- castDataTypes(d.vrl)

# Daten aggregieren (1 Datensatz je vnr und behj)
d.vrl_one <- aggregate(
  cbind(bestand, praemie, ra, betrag, kobe, netto, belege) ~
    (vnr+sex+gebj+alter+ag+agr+einjahr+ausjahr+verweildauer+todesjahr) * 
    franchise*model*unfc*spitalflag*mediflag*behj,
  data = d.vrl, sum)
# sortieren
d.vrl_one <- d.vrl_one[with(d.vrl_one, order(vnr, behj)),]
# aggregierte Daten exportieren
#write.table(d.vrl_one, "daten/daten_vrl_one.csv", sep="\t")

saveRDS(d.vrl, "daten/dvrl.rds")
saveRDS(d.vrl_one, "daten/dvrl_one.rds")
nanoparquet::write_parquet(d.vrl, "daten/dvrl.parquet")
nanoparquet::write_parquet(d.vrl_one, "daten/dvrl_one.parquet")

d.vrl_17 <- read.csv2("daten/daten_vrl-17.csv", header = TRUE)

d.vrl_17 <- castDataTypes(d.vrl_17)

saveRDS(d.vrl_17, "daten/dvrl_one_17.rds")
nanoparquet::write_parquet(d.vrl_17, "daten/dvrl_one_17.parquet")