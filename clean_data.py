# this script requires that raw rfrhpr and rfrr data files for years 2021 - 2023 are loaded into the working directory
# additionally RUCA2010zipcode.csv must also be in the working directory

import numpy as np
import pandas as pd

files_names = [('mup_dme_ry25_p05_v10_dy21_rfrhpr.csv','mup_dme_ry25_p05_v10_dy21_rfrr.csv'),
               ('mup_dme_ry25_p05_v10_dy22_rfrhpr.csv','mup_dme_ry25_p05_v10_dy22_rfrr.csv'),
               ('mup_dme_ry25_p05_v10_dy23_rfrhpr.csv','mup_dme_ry25_p05_v10_dy23_rfrr.csv')]

rfrhpr = {}
rfrr = {}

dy = 20
for file_name in files_names:
    dy += 1
    # Create DataFrame from the file content

    # ensure Rfrg_Prvdr_State_FIPS & Rfrg_Prvdr_Zip5 are imported as str to aviod data type conflicts
    df_rfrhpr = pd.read_csv(file_name[0],dtype={'Rfrg_Prvdr_State_FIPS':str,'Rfrg_Prvdr_Zip5':str}) 
    df_rfrr = pd.read_csv(file_name[1],dtype={'Rfrg_Prvdr_State_FIPS':str,'Rfrg_Prvdr_Zip5':str}) 

    # save only the npi, supplier rental indicator, and numeric columns for rfrhpr
    rfrhpr[dy] = df_rfrhpr[['Rfrg_NPI','Suplr_Rentl_Ind','Tot_Suplrs','Tot_Suplr_Benes','Tot_Suplr_Clms','Tot_Suplr_Srvcs','Avg_Suplr_Sbmtd_Chrg','Avg_Suplr_Mdcr_Alowd_Amt','Avg_Suplr_Mdcr_Pymt_Amt','Avg_Suplr_Mdcr_Stdzd_Amt']]
    # save only the npi and beneficiary columns for rfrr
    idx = pd.Index(['npi'])
    idx = idx.append(df_rfrr.columns[56:])
    rfrr[dy] = df_rfrr[idx] 

lens21 = (len(rfrhpr[21]),len(rfrr[21]))
lens22 = (len(rfrhpr[22]),len(rfrr[22]))
lens23 = (len(rfrhpr[23]),len(rfrr[23]))

# arrays of year values
rfrhpr_yrs_21 = np.full(lens21[0], 2021)
rfrhpr_yrs_22 = np.full(lens22[0], 2022)
rfrhpr_yrs_23 = np.full(lens23[0], 2023)
rfrr_yrs_21 = np.full(lens21[1], 2021)
rfrr_yrs_22 = np.full(lens22[1], 2022)
rfrr_yrs_23 = np.full(lens23[1], 2023)

# concatenate
rfrhpr_yrs = np.concatenate((rfrhpr_yrs_21, rfrhpr_yrs_22, rfrhpr_yrs_23))
rfrr_yrs = np.concatenate((rfrr_yrs_21, rfrr_yrs_22, rfrr_yrs_23))

# combine dfs
df_rfrhpr_raw = pd.concat([rfrhpr[21],rfrhpr[22],rfrhpr[23]],axis=0)
df_rfrr_raw = pd.concat([rfrr[21],rfrr[22],rfrr[23]],axis=0)

# add year columns
df_rfrhpr_raw['Year'] = rfrhpr_yrs
df_rfrr_raw['Year'] = rfrr_yrs


# Clean the rfrhpr data
# impute missing values using methodology of Khoshgoftaar & Johnson i.e. imputing 5 for missing Tot_Suplr_Benes, the only column with nulls
df_rfrhpr_clean = df_rfrhpr_raw.fillna(5)


# Clean the rfrr data
df_rfrr_clean = df_rfrr_raw.fillna(0.) # prior work suggests it is appropriate to impute zero for missing beneficiary information

# write-out results to csv
df_rfrhpr_clean.to_csv('DMEPOS_rfrhpr_clean.csv', index=False) 
df_rfrr_clean.to_csv('DMEPOS_rfrr_clean.csv', index=False) 