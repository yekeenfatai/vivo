import pandas as pd
from glob import glob
import os
import re


filepaths = glob("data/OLD DEMO SALES ORDER-*.csv")
files = glob("data/sold_*.csv")
filename_soldimeis = f"data/sold_demophones_imeis_{pd.Timestamp.today().strftime('%Y_%m_%d_%X').replace(":","_")}.csv"
filename_month = f"data/sold_imeis_month_to_date_{pd.Timestamp.today().strftime('%Y_%m_%d_%X').replace(":","_")}.csv"




def get_imei(filepath):
    # read csv into DataFrame
    df = pd.read_csv(filepath,header=1)
    # subset the dataframe
    appr_mask = (df["审批状态"] == "Running") | (df["审批状态"]  == "已结束")
    approval_mask = (df["审批结果"] == "Approved") | (df["审批结果"] == '--')
    df = df[appr_mask &  approval_mask]

    data = df["审批记录"].str.extractall(r'(86\d{13})')
    data_model = df["Model"].str.extractall(r'(86\d{13})')

    df_imeis = pd.DataFrame({"IMEI":data[0].unique()})
    df_model_imeis = pd.DataFrame({"IMEI":data_model[0].unique()})

    df_merge = pd.concat([df_imeis,df_model_imeis],ignore_index=True)

    filename = filename_soldimeis
    cleaned_df = pd.DataFrame({"IMEI":df_merge["IMEI"].unique()})
    cleaned_df.to_csv(filename, index=False)
    return "Done", cleaned_df.shape[0]



def month_to_date_demophone(filepath):
    df = pd.read_csv(filepath, header=1)
    appr_mask = (df["审批状态"] == "Running") | (df["审批状态"]  == "已结束")
    approval_mask = (df["审批结果"] == "Approved") | (df["审批结果"] == '--')
    df = df[appr_mask & approval_mask]
    df["Approval"]=df["审批结果"]
    columns= ["Department","Model Status","Policy status","Model","QTY","审批编号","Approval","创建时间","当前负责人"]
    df["Model"] = (df["Model"].str.replace(" Lite","Lite")
     .str.replace(" LITE","Lite")
     .str.replace("lite","Lite")
     .str.replace("LITE","Lite")
     .str.replace("S","s")
     .str.replace("/","")
     .str.replace("+"," ")
     .str.split(" ",expand=True)[0])
    df["Department"] = (df["Department"].str.replace(" Branch","")
                        .str.replace("Port Harcourt","PHC").str.upper())
    df = df[columns]
    filename = filename_month
    df.to_csv(filename,index=False)
    return sum(df["QTY"])



def removeprev_gen_file(files):
    for file in files:
        os.remove(file)
    


def remove_extrafile(files):
    if len(files) > 1:
        marker = [int("".join(re.findall(r'\d',file))) for file in files]
        for file in files:
            if str(min(marker)) in file:
                os.remove(file)
                break



if __name__ == '__main__':
    print(filepaths[0])
    removeprev_gen_file(files)
    remove_extrafile(filepaths)
    print(get_imei(filepath=filepaths[0]))
    print(month_to_date_demophone(filepath=filepaths[0]))
    