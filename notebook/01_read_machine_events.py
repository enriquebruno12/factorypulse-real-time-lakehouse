# Databricks notebook source
events = spark.read.json('/Volumes/workspace/default/raw/extracted_events.jsonl')
display(events)

# COMMAND ----------

print(events.count())
events.selectExpr('sum(units_produced) as total_units').show()

# COMMAND ----------

events.printSchema()

# COMMAND ----------

# MAGIC %skip
# MAGIC events.write.format('delta').saveAsTable('workspace.default.bronze_machine_events')

# COMMAND ----------

bronze_events = spark.table('workspace.default.bronze_machine_events')

# COMMAND ----------

bronze_events.count()

# COMMAND ----------

from pyspark.sql.functions import to_timestamp

silver_events = bronze_events.withColumn('event_at', to_timestamp('event_at'))
silver_events.printSchema()
                         

# COMMAND ----------

silver_events.filter('event_at is NULL').count()

# COMMAND ----------

silver_events = silver_events.withColumn('created_at',to_timestamp('created_at'))
silver_events.printSchema()

# COMMAND ----------

silver_events.filter('event_at is NULL').count()

# COMMAND ----------

# MAGIC %skip
# MAGIC silver_events.write.format('delta').saveAsTable('workspace.default.silver_machine_events')

# COMMAND ----------

spark.table('workspace.default.silver_machine_events').count()

# COMMAND ----------

silver_events = spark.table('workspace.default.silver_machine_events')

# COMMAND ----------

from pyspark.sql.functions import to_date

events_with_date = silver_events.withColumn('event_date',to_date('event_at'))

# COMMAND ----------

events_with_date.select('event_at','event_date').show()

# COMMAND ----------

daily_production = events_with_date.groupBy('machine_id','event_date').sum('units_produced')
daily_production.show()

# COMMAND ----------

daily_production = daily_production.withColumnRenamed('sum(units_produced)','total_uniits_produced')
daily_production.show()

# COMMAND ----------

# MAGIC %skip
# MAGIC daily_production.write.format('delta').saveAsTable('workspace.default.gold_daily_production')

# COMMAND ----------

spark.table('workspace.default.gold_daily_production').show()

# COMMAND ----------

