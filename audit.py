import pandas as pd
from glob import glob
import os
import re


filepaths = glob("data/Demo Phone Audit-*.csv")

files = glob("data/*_audited_imeis.csv")






sold_csv = "data/SOLD IMEIS.csv"


def audit_wrangle(filepath):
    """CLean audit file downloaded on dingtalk

    Parameter:
    ----------
    filepath: str
              file location on the system
    return:   pd.DataFrame            
    """
    # read csv into DataFrame
    df = pd.read_csv(filepath,header=1)
    # create approval mask
    approv_mask = ((df["审批状态"] == "已结束") & (df["审批结果"] == "Approved") )
    # remove non numeric imeis
    # df["IMEI"] = df["IMEI"].str.strip()
    imei_mask = (pd.to_numeric(df["IMEI"],errors='coerce').isnull() == False)
    # remove non 15 digits IMEIs
    mask_not15 = df["IMEI"].apply(lambda x: len(str(x)) == 15)
    df = df[approv_mask & imei_mask & mask_not15]
    # remove duplicates
    clearned_IMEIs = df["IMEI"].astype(int).unique()
    data = pd.DataFrame({"IMEI":clearned_IMEIs})
    return data


def remove_sold_imeis(audit_filepath, sold_filepath):
    """Remove sold IMEIs from cleaned audited IMEIs

        Parameters:
        -----------
        audit_filepath: str
                        filepath of the downloaded audit file from dingtalk
        sold_filepath:  str
                        filepath of the sold EOL IMEIs
        return:         dict
    """
    # clean audit csv file
    df_audit = audit_wrangle(audit_filepath)
    # convert the cleaned IMEIs to list
    audit = df_audit["IMEI"].to_list()
    # read sold IMEI csv into Dataframe
    df_sold = pd.read_csv(sold_filepath,low_memory=False)
    # convert the sold IMEIs to list
    sold = df_sold["IMEI"].to_list()
    # remove sold IMEIs from audited IMEIs
    cleaned_imeis =    [imei for imei in audit if imei not in sold]
    # read the remaining audited imeis into Dataframe
    df = pd.DataFrame({"cleaned_imeis":cleaned_imeis})
    # create a timestamped file name for the remaining audited file
    filename = f"data/{pd.Timestamp.today().strftime("%Y_%m_%d %X").replace(":","_")}_audited_imeis.csv"
    # read dataframe to csv
    df.to_csv(filename,index=False)
    # returns the number of the cleaned audited imeis"
    return {"cleaned_imeis":len(df)}


def removeprev_gen_file(files):
    for file in files:
        os.remove(file)

def remove_extrafile(files):
    if len(files) > 1:
        marker = [int("".join(re.findall(r'\d',file))) for file in files]
        for file in files:
            if str(min(marker)) in file:
                os.remove(file)
                return

if __name__ == '__main__':
    removeprev_gen_file(files)
    remove_extrafile(filepaths)
    print(filepaths[0])
    remove_sold_imeis(filepaths[0], sold_csv)