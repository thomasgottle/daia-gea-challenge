# Databricks notebook source
df = spark.read.table("gpr_ppr_plant_enriched")

jdbc_url = (
    "jdbc:sv600112\GP_Excellence,58239"
    "databaseName=GPR;encrypt=true;trustServerCertificate=true"
)

props = {
    "user": "GLOBAL.SqlAccess.gen@gea.com",
    "password": "#yc3dSGjj5+g",
    "driver": "com.microsoft.sqlserver.jdbc.SQLServerDriver"
}

(df  # your DataFrame
 .write
 .mode("overwrite")             
 .format("jdbc")
 .option("url", jdbc_url)
 .option("dbtable", "dbo.TargetTable")
 .option("batchsize", 10000)  # tune for your network/DB
 .option("numPartitions", 8)  # match your DF partitions & DB capacity
 .save())