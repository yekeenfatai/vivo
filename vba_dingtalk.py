import pandas as pd
from glob import glob
import os
import re

filepaths = glob("data/VBA DEMO PHONE APK FORM-*.csv")

files = glob("data/VBA *.csv")





def vba_wrangle(filepath,vba_sort='VBA application'):
    # read csv into dataframe
    df = pd.read_csv(filepath, header=1)
    # creating masks
    mask = df["Sort"] == vba_sort
    mask_approv = (df["审批状态"] == 'Running') | (df["审批状态"] == '已结束')
    mask_approval =(df["审批结果"] == '--') | (df["审批结果"] == 'Approved')
    df = df[mask & mask_approv & mask_approval]
    if vba_sort == 'VBA application':
        columns = ['IMEI.1',"Sort","审批编号","Model.2","Department（Branch，Not HONGXING）",'Shop Name(As per V - Work)',"当前负责人","审批结果","更新时间","审批记录"]
    if vba_sort == 'VBA Return':
        columns = ['IMEI',"Sort","Model.1","Department（Branch，Not HONGXING）",'Shop Name(As per V - Work)',"审批编号","当前负责人","审批结果","更新时间","审批记录"]
    df = df[columns]
    df["IMEI"] = df[columns[0]].str.strip()
    filename = f"data/{vba_sort}_{pd.Timestamp.today().strftime("%Y_%m_%d %X").replace(":","_")}.csv"
    df.to_csv(filename,index=False)
    return {vba_sort:len(df)}


# def removeprev_gen_file(files):
#     for file in files:
#         os.remove(file)
    


# def remove_extrafile(files):
#     if len(files) > 1:
#         marker = [int("".join(re.findall(r'\d',file))) for file in files]
#         for file in files:
#             if str(min(marker)) in file:
#                 os.remove(file)
#                 break



if __name__ == '__main__':
    print(filepaths[0])
    # removeprev_gen_file(files)
    # remove_extrafile(filepaths)
    # print(vba_wrangle(filepath=filepaths[0]))
    print(vba_wrangle(filepath=filepaths[0]))