# Databricks notebook source
# Placeholder KPI calculations

# For Layer 2

df_layer2 = df_layer2.withColumns({
    "DeliveryPerformance": 
        F.col("KFPOe_Time") / F.col("KFPOe_Prod"),
    "OtherCostCenterCost": 
        F.col("KFPCe_CCCo") - F.col("KFPCe_PerC") - F.col("KFPCe_Depr") - F.col("KFPCe_EneC") - F.col("KFPCe_CWfd") - F.col("KFPCe_OsSd") - F.col("KFPCe_RepW") - F.col("KFPCe_RLLB") - F.col("KFPCe_Supp"),
})

# Fo Layer 4

df_layer4 = df_layer4.withColumns({
    "Temps": 
        F.col("KFAHe_Hire") / F.col("KFGDe_HpSh") / F.col("KFGDe_Days"),
    #"TheoreticalAttendance": 
        #F.col("KFGDe_HpSh") * F.col("KFGDe_FTEs") * F.col("KFGDe_Days"),
    #"NormalAttendance": 
        #(F.col("KFGDe_HpSh") * F.col("KFGDe_FTEs") * F.col("KFGDe_Days")) + F.col("KFAHe_Vaca") + F.col("KFAHe_Sick"),
    #"OwnAttendance": 
        #((F.col("KFGDe_HpSh") * F.col("KFGDe_FTEs") * F.col("KFGDe_Days")) + F.col("KFAHe_Vaca") + F.col("KFAHe_Sick")) + F.col("KFAHe_Boro") + F.col("KFAHe_Over"),
    #"Attendance": 
        #(((F.col("KFGDe_HpSh") * F.col("KFGDe_FTEs") * F.col("KFGDe_Days")) + F.col("KFAHe_Vaca") + F.col("KFAHe_Sick")) + F.col("KFAHe_Boro") + F.col("KFAHe_Over")) + F.col("KFAHe_Hire"),
    "KFAHc_SicP": 
        F.col("KFAHc_SicP")*-100,
    "KFAHc_Effi": 
        F.col("KFAHc_Effi")*100,
    "KFAHc_FlxP": 
        F.col("KFAHc_FlxP")*100,
    "BookedHPerFTETemps": 
        F.col("KFPHe_Book") / (F.col("KFGDe_FTEs")+F.col("KFAHc_Temps")),
    "BookedHInTime": 
        (F.col("KFPOe_Time") / F.col("KFPOe_Prod")) * F.col("KFPHe_Book"),
    "BudgetedHourse": 
        F.col("KFPHe_Budg") / 12,
    "Utilization": 
        F.col("KFPHe_Book") / (F.col("KFPHe_Budg") / 12),
    "AdjustedBudgetedHours": 
        F.col("KFPHe_Budg") * (F.col("KFGDe_Days") / 290),
    "AdjustedUtilization": 
        F.col("KFPHe_Book") / (F.col("KFPHe_Budg") * (F.col("KFGDe_Days") / 290)),
    "ProductionHours": 
        F.col("KFPHe_Book") + F.col("KFPHe_Outs"),
    "DeliveryPerformance": 
        F.col("KFPOe_Time") / F.col("KFPOe_Prod"),
    "OtherCostCenterCost": 
        F.col("KFPCe_CCCo") - F.col("KFPCe_PerC") - F.col("KFPCe_Depr") - F.col("KFPCe_EneC") - F.col("KFPCe_CWfd") - F.col("KFPCe_OsSd") - F.col("KFPCe_RepW") - F.col("KFPCe_RLLB") - F.col("KFPCe_Supp"),
    "CostPerBookedH": 
        F.col("KFPCe_CCCo") / F.col("KFPHe_Book"),
    "CostAbsorptionRate": 
        F.col("KFPCe_CoAb") / F.col("KFPCe_CCCo"),
    "CostPerBookedH": 
        F.col("KFPCe_CCCo") / F.col("KFPHe_Book"),
    "CostAbsorption": 
        F.col("KFPCe_CoAb") / F.col("KFPCe_CCCo")
})

