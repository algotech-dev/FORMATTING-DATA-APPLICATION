import os
import pandas as pd
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import numpy as np
from datetime import datetime, timedelta
import logging
import sys
import re
import warnings
warnings.filterwarnings("ignore")

def mcx_min(df):
    output = []
    three_min = []
    start_time = datetime(1900, 1, 1, 10, 00, 59)  # Change this to your desired start time
    timelist = [(start_time + timedelta(minutes=i-1)) for i in range(1, 811)]
    time_df = pd.DataFrame({'TIME' : timelist})
    grouped = df.groupby(['DATE', 'SYMBOL', 'EXPIRY_DATE', 'OPTION_TYPE']).agg(COUNT=('TIME', 'count')).reset_index()
    
    for index,row in grouped.iterrows():
        if row.COUNT == 810:
            inner_df = df[(df['DATE'] == row.DATE) & (df['SYMBOL'] == row.SYMBOL) & (df['EXPIRY_DATE'] == row.EXPIRY_DATE) & (df['OPTION_TYPE'] == row.OPTION_TYPE)].reset_index(drop=True)
            inner_df['CUMMULATIVE_VOLUME'] = inner_df['VOLUME_IN_LOT'].cumsum()
            output.append(inner_df.copy())
            inner_df['TIME'] = pd.to_datetime(inner_df['TIME'], format="%H:%M:%S")
            inner_df = inner_df.set_index(inner_df['TIME'])
            t = inner_df.groupby(pd.Grouper(freq="3Min")).agg({
                'DATE' : "first", 
                'TIME_FRAME' : 'first',
                'INSTRUMENT' : 'first', 
                'EXPIRY_MONTH': 'first', 
                "EXPIRY_WEEK" : "first",
                "SYMBOL" : "first",
                "EXPIRY_DATE": "first",
                "EXPIRY_DAY": "first",
                "DAYS_TO_EXPIRY": "first",
                "STRIKE_PRICE": "first",
                "OPTION_TYPE": "first",
                "CANDLE_COUNT" : "first",
                'OPEN' : "first", "HIGH": "max", "LOW" : "min", "CLOSE" : "last",
                "LOT_SIZE" : "first",
                "VOLUME_IN_LOT" : "sum"
            }).reset_index()

            
            t['TIME'] = (t['TIME'] + timedelta(seconds=59)).dt.time
            t = t[['DATE', 'TIME_FRAME', 'INSTRUMENT', 'EXPIRY_MONTH', 'EXPIRY_WEEK',    'SYMBOL', 'EXPIRY_DATE', 'EXPIRY_DAY',  'DAYS_TO_EXPIRY', 'STRIKE_PRICE', 'OPTION_TYPE',  'CANDLE_COUNT',  'TIME',  'OPEN',    'HIGH'  ,   'LOW' ,  'CLOSE' , 'LOT_SIZE'  ,'VOLUME_IN_LOT']]
            t['TIME_FRAME'] = "3_MIN"
            t['CANDLE_COUNT'] = t.index + 1
            three_min.append(t)
        else:
            inner_df = df[(df['DATE'] == row.DATE) & (df['SYMBOL'] == row.SYMBOL) & (df['EXPIRY_DATE'] == row.EXPIRY_DATE) & (df['OPTION_TYPE'] == row.OPTION_TYPE)].reset_index(drop=True)
            inner_df['TIME'] = pd.to_datetime(inner_df['TIME'], format="%H:%M:%S")
            merged = pd.merge(inner_df, time_df, how="outer", on="TIME", indicator=True)
            merged['TIME'] = merged['TIME'].dt.strftime("%H:%M:%S")
            merged['DATE'] = inner_df.iloc[0]['DATE']
            merged['DAY'] = inner_df.iloc[0]['DAY']
            merged['TIME_FRAME'] = inner_df.iloc[0]['TIME_FRAME']
            merged['INSTRUMENT'] = inner_df.iloc[0]['INSTRUMENT']
            merged['EXPIRY_MONTH'] = inner_df.iloc[0]['EXPIRY_MONTH']
            merged['EXPIRY_WEEK'] = inner_df.iloc[0]['EXPIRY_WEEK']
            merged['SYMBOL'] = inner_df.iloc[0]['SYMBOL']
            merged['EXPIRY_DATE'] = inner_df.iloc[0]['EXPIRY_DATE']
            merged['EXPIRY_DAY'] = inner_df.iloc[0]['EXPIRY_DAY']
            merged['DAYS_TO_EXPIRY'] = inner_df.iloc[0]['DAYS_TO_EXPIRY']
            merged['STRIKE_PRICE'] = inner_df.iloc[0]['STRIKE_PRICE']
            merged['OPTION_TYPE'] = inner_df.iloc[0]['OPTION_TYPE']
            merged['CANDLE_COUNT'] = merged.index + 1
            merged['LOT_SIZE'] = inner_df.iloc[0]['LOT_SIZE']
            merged['VOLUME_IN_LOT'] = merged['VOLUME_IN_LOT'].fillna(0)
            merged['CUMMULATIVE_VOLUME'] = merged['VOLUME_IN_LOT'].cumsum()
            merged.drop(columns=['_merge'],inplace=True)
            merged = merged.fillna(method='bfill')
            rows_with_nan = merged[merged.isna().any(axis=1)]

            if not rows_with_nan.empty:
                merged = merged.fillna(method="ffill")
                            
            rows_with_nan = merged[merged.isna().any(axis=1)]
            if not rows_with_nan.empty:
                print(merged)
                print("This ticker has NaN values after doing bfill and ffill")
                sys.exit()
            output.append(merged.copy())

            #3min
            merged['TIME'] = pd.to_datetime(merged['TIME'], format = "%H:%M:%S")
            merged = merged.set_index('TIME')
            t = merged.groupby(pd.Grouper(freq='3Min')).agg({
                'DATE' : "first", 
                'TIME_FRAME' : 'first',
                'INSTRUMENT' : 'first', 
                'EXPIRY_MONTH': 'first', 
                "EXPIRY_WEEK" : "first",
                "SYMBOL" : "first",
                "EXPIRY_DATE": "first",
                "EXPIRY_DAY": "first",
                "DAYS_TO_EXPIRY": "first",
                "STRIKE_PRICE": "first",
                "OPTION_TYPE": "first",
                "CANDLE_COUNT" : "first",
                'OPEN' : "first", "HIGH": "max", "LOW" : "min", "CLOSE" : "last",
                "LOT_SIZE" : "first",
                "VOLUME_IN_LOT" : "sum"
                }).reset_index()
            t['TIME'] = (t['TIME'] + timedelta(seconds=59)).dt.time
            t = t[['DATE', 'TIME_FRAME', 'INSTRUMENT', 'EXPIRY_MONTH', 'EXPIRY_WEEK',    'SYMBOL', 'EXPIRY_DATE', 'EXPIRY_DAY',  'DAYS_TO_EXPIRY', 'STRIKE_PRICE', 'OPTION_TYPE',  'CANDLE_COUNT',  'TIME',  'OPEN',    'HIGH'  ,   'LOW' ,  'CLOSE' , 'LOT_SIZE'  ,'VOLUME_IN_LOT']]
            t['TIME_FRAME'] = "3_MIN"
            t['CANDLE_COUNT'] = t.index + 1
            three_min.append(t)


    output_df = pd.concat(output, ignore_index=True)
    three_min_df = pd.concat(three_min, ignore_index=True)
    return output_df, three_min_df

def browse_folder():
    folder_path = filedialog.askdirectory(title="Select Raw Data Folder")
    raw_path.set(folder_path)

def format_data():
    raw = raw_path.get()
    parent_directory = os.path.dirname(raw)

    # Check if raw folder exists
    if not os.path.exists(raw):
        messagebox.showerror("Error", "Selected folder does not exist.")
        return
    
    try:
        formatted_min_path = os.path.join(parent_directory, "FORMATTED", "1MIN")
        error_path_min_path = os.path.join(parent_directory, "FORMATTED", "1MIN-ERROR")
        formatted_eod_path = os.path.join(parent_directory, "FORMATTED", "EOD")
        error_path_eod_path = os.path.join(parent_directory, "FORMATTED", "EOD-ERROR")
        rbt_path = os.path.join(parent_directory, "FORMATTED", "RBT")
        merged_path = os.path.join(parent_directory, "FORMATTED", "MERGED")
        three_min_path = os.path.join(parent_directory, "FORMATTED", "3MIN")

        os.makedirs(formatted_min_path, exist_ok=True)
        os.makedirs(error_path_min_path, exist_ok=True)
        os.makedirs(formatted_eod_path, exist_ok=True)
        os.makedirs(error_path_eod_path, exist_ok=True)
        os.makedirs(rbt_path, exist_ok=True)
        os.makedirs(merged_path, exist_ok=True)
        os.makedirs(three_min_path, exist_ok=True)

        print(f"Created directory: {formatted_min_path}")
        print(f"Created directory: {error_path_min_path}")
        print(f"Created directory: {formatted_eod_path}")
        print(f"Created directory: {error_path_eod_path}")
        print(f"Created directory: {rbt_path}")
        print(f"Created directory: {merged_path}")
        if getattr(sys, 'frozen', False):
            # If the app is frozen (PyInstaller)
            app_path = sys._MEIPASS
        else:
            app_path = os.path.abspath(".")

        df = pd.read_excel(os.path.join(app_path, "Candle_Counter(MCX).xlsx"))
        candleSequenceMap = df.set_index('Timing')['Candle series'].to_dict()

        reference_file_path = os.path.join(app_path, "Reference file.csv")
        reference_file = pd.read_csv(reference_file_path)
        print(reference_file)
        reference_file = reference_file[['DATE', 'SYMBOL', 'GFD_EXP_DATE', 'EXPIRY_DATE', 'EXPIRY_MONTH', 'LOT_SIZE']]
        try:
            reference_file['DATE'] = pd.to_datetime(reference_file['DATE'], format="%Y-%m-%d")
        except:
            reference_file['DATE'] = pd.to_datetime(reference_file['DATE'], format="%d-%m-%Y")
        reference_file['SYMBOL'] = reference_file['SYMBOL'].str.strip()
        reference_file['GFD_EXP_DATE'] = reference_file['GFD_EXP_DATE'].str.strip()
        try:
            reference_file['EXPIRY_DATE'] = pd.to_datetime(reference_file['EXPIRY_DATE'], format="%Y-%m-%d")
        except:
            reference_file['EXPIRY_DATE'] = pd.to_datetime(reference_file['EXPIRY_DATE'], format="%d-%m-%Y")
        

        selected_year = year_combobox.get()  # Get the selected year from the dropdown
        selected_month = month_combobox.get()  # Get the selected month from the dropdown
        valid_files = f"{selected_month}{selected_year}"

        ref_temp = reference_file[(reference_file['DATE'].dt.month == int(selected_month)) & (reference_file['DATE'].dt.year == int(selected_year))]
        if ref_temp.empty:
            print("No data found for the selected month and year.")
            print("updating reference files...")
            new_references_files_path = os.path.join(parent_directory, "BHAV")
            df_list = []
            for i in os.listdir(new_references_files_path):
                bhav_df = pd.read_csv(os.path.join(new_references_files_path,i))
                bhav_df.columns = bhav_df.columns.str.upper()
                bhav_df.rename(columns={'INSTRUMENT NAME' : 'INSTRUMENT', "EXPIRY DATE" : 'EXPIRY_DATE', 'OPTION TYPE' : 'OPTION_TYPE', 'STRIKE PRICE' : 'STRIKE_PRICE',},inplace=True)

                bhav_df['SYMBOL'] = bhav_df['SYMBOL'].str.strip()
                bhav_df = bhav_df[bhav_df['SYMBOL'].isin(['CRUDEOIL', 'NATURALGAS', 'SILVERM', 'SILVERMIC'])]
                bhav_df = bhav_df[bhav_df['INSTRUMENT'] == "FUTCOM"]

                bhav_df['EXPIRY_MONTH'] = bhav_df.groupby('SYMBOL').cumcount() + 1
                bhav_df = bhav_df[bhav_df['EXPIRY_MONTH'] < 3]
                bhav_df['EXPIRY_MONTH'] = "M" + bhav_df['EXPIRY_MONTH'].astype(str)
                bhav_df['LOT_SIZE'] = (bhav_df["VOLUME(IN 000'S)"].str.split(" ").str[0].astype(float) * 1000).astype(int) / bhav_df['VOLUME(LOTS)']
                bhav_df['GFD_EXP_DATE'] = pd.to_datetime(bhav_df['EXPIRY_DATE'], format="%d%b%Y").dt.strftime("%d%b%y").str.upper()
                bhav_df['EXPIRY_DATE'] = pd.to_datetime(bhav_df['EXPIRY_DATE'], format="%d%b%Y")
                bhav_df['DATE'] = pd.to_datetime(bhav_df['DATE'], format="%d %b %Y")
                bhav_df = bhav_df[['DATE', 'SYMBOL', 'GFD_EXP_DATE', 'EXPIRY_DATE', 'EXPIRY_MONTH', 'LOT_SIZE' ]]
                df_list.append(bhav_df)
            total_new_ref_file_df = pd.concat(df_list,ignore_index=True)
            reference_file = pd.concat([reference_file,total_new_ref_file_df],ignore_index=True)
            if not total_new_ref_file_df.empty:
                print(total_new_ref_file_df)
                total_new_ref_file_df.to_csv(reference_file_path, mode='a', header=False, index=False)
                print(f"Appended new mcx reference data to {reference_file_path}")
        ref_temp = reference_file[(reference_file['DATE'].dt.month == int(selected_month)) & (reference_file['DATE'].dt.year == int(selected_year))]
        if ref_temp.empty:
            messagebox.showerror("Error", "Please add bhav copy files for the selected month and year")
            
        
        def format_min(min_df):
            min_df.columns = min_df.columns.str.upper()

            min_df = min_df[min_df['TICKER'].str.startswith(('CRUDEOIL', 'NATURALGAS', 'SILVERM', 'SILVERMIC'))].reset_index(drop=True)
            min_df = min_df[~min_df['TICKER'].str.endswith(('PE.MCX', 'CE.MCX'))].reset_index(drop=True)

           

            try:
                min_df['DATE'] = pd.to_datetime(min_df['DATE'], format="%d/%m/%Y")
            except:
                try:
                    min_df['DATE'] = pd.to_datetime(min_df['DATE'], format="%Y/%m/%d")
                except:
                    try:
                        min_df['DATE'] = pd.to_datetime(min_df['DATE'], format="%Y-%m-%d")
                    except:
                        min_df['DATE'] = pd.to_datetime(min_df['DATE'], format="%d-%m-%Y")
            
            def extract_symbol_expiry(ticker):
                match_symbol = re.search(r'^(.*?)(\d{2})([A-Z]{3})(\d{2})FUT\.MCX$', ticker)
                match_expiry = re.search(r"(\d{2})([A-Z]{3}\d{2})FUT\.MCX$", ticker)
                
                if match_symbol:
                    symbol = match_symbol.group(1)  # Extract symbol
                else:
                    print(ticker, "SYMBOL NOT MATCHED")
                    sys.exit()
                
                if match_expiry:
                    expiry = match_expiry.group(1) + match_expiry.group(2)  # Combine expiry year and month
                else:
                    print(ticker, "EXPIRY NOT MATCHED")
                    sys.exit()
                
                return symbol, expiry

            # Apply the function to the 'TICKER' column
            min_df[['SYMBOL', 'GFD_EXP_DATE']] = min_df['TICKER'].apply(lambda x: pd.Series(extract_symbol_expiry(x)))

            min_df = min_df[min_df['SYMBOL'].isin(['CRUDEOIL', 'NATURALGAS', 'SILVERM', 'SILVERMIC'])]
            min_df = min_df[['DATE', 'SYMBOL', 'GFD_EXP_DATE', 'TIME', 'OPEN', 'HIGH', 'LOW', 'CLOSE', 'VOLUME']]
        
            merged = pd.merge(min_df, reference_file, how="left", on=['DATE', 'SYMBOL', 'GFD_EXP_DATE'], indicator=True)
            error_rows = merged[merged['_merge'] != "both"]
            merged = merged[merged['_merge'] == "both"].drop_duplicates()
            del min_df
            merged['DAY'] = merged['DATE'].dt.day_name().str.upper()
            merged['TIME_FRAME'] = "1_MIN"
            merged['INSTRUMENT'] = "FUT_MCX"
            merged['EXPIRY_WEEK'] = "XX"
            merged['EXPIRY_DAY'] = merged['EXPIRY_DATE'].dt.day_name().str.upper()
            merged['DAYS_TO_EXPIRY'] = (merged['EXPIRY_DATE'] - merged['DATE']).dt.days
            merged['STRIKE_PRICE'] = "XX"
            merged['OPTION_TYPE'] = "XX"
            merged['TIME'] = pd.to_datetime(merged['TIME'], format='%H:%M:%S').dt.time

            # Process after-market and before-market hours data
            def assign_candle_count(time):
                morning_cutoff = pd.to_datetime("10:00:59", format='%H:%M:%S').time()
                evening_cutoff = pd.to_datetime("23:29:59", format='%H:%M:%S').time()
                if time < morning_cutoff:
                    return -2
                elif time > evening_cutoff:
                    return -1
                else:
                    return time
            
            merged['CANDLE_COUNT'] = merged['TIME'].apply(assign_candle_count)
            
            merged['CANDLE_COUNT'] = merged['CANDLE_COUNT'].map(candleSequenceMap).fillna(merged['CANDLE_COUNT']).astype(int)
            
            def process_after_market_hours_filtered_data(df):
                filtered_df = df[df['CANDLE_COUNT'] == -1]
                new_result = filtered_df.groupby(['SYMBOL', 'EXPIRY_DATE']).agg(sum=('VOLUME', 'sum'),count=('VOLUME', 'count'),index=('VOLUME', lambda x: x.index[-1])).reset_index()
                for index,row in new_result.iterrows():

                    # Extract values from the row
                    symbol = row['SYMBOL']
                    expiry_date = row['EXPIRY_DATE']
                    sum_value = row['sum']
                    row_index = row['index']
                    
                    # Group by the required columns in df to find matching rows
                    group = df[(df['SYMBOL'] == symbol) &
                            (df['EXPIRY_DATE'] == expiry_date)]
                    if not group[group['CANDLE_COUNT'] != -1].empty:
                        grouped_filtered = group[group['CANDLE_COUNT'] != -1]
                        df.at[grouped_filtered.index[-1], 'VOLUME'] += sum_value
                    else:
                        df.at[row_index, 'VOLUME'] = sum_value
                        df.at[row_index, 'TIME'] = "23:29:59"
                        df.at[row_index, 'CANDLE_COUNT'] = 810
                df = df[df['CANDLE_COUNT'] != -1]
                return df
            
            def process_before_market_hours_filtered_data(df):
                filtered_df = df[df['CANDLE_COUNT'] == -2]
                new_result = filtered_df.groupby(['SYMBOL', 'EXPIRY_DATE']).agg(sum=('VOLUME', 'sum'),count=('VOLUME', 'count'),index=('VOLUME', lambda x: x.index[-1])).reset_index()
                for index,row in new_result.iterrows():

                    # Extract values from the row
                    symbol = row['SYMBOL']
                    expiry_date = row['EXPIRY_DATE']
                    sum_value = row['sum']
                    row_index = row['index']
                    
                    # Group by the required columns in df to find matching rows
                    group = df[(df['SYMBOL'] == symbol) &
                            (df['EXPIRY_DATE'] == expiry_date)]
                    if not group[group['CANDLE_COUNT'] != -2].empty:
                        grouped_filtered = group[group['CANDLE_COUNT'] != -2]
                        df.at[grouped_filtered.index[0], 'VOLUME'] += sum_value
                    else:
                        df.at[row_index, 'VOLUME'] = sum_value
                        df.at[row_index, 'TIME'] = "10:00:59"
                        df.at[row_index, 'CANDLE_COUNT'] = 810
                df = df[df['CANDLE_COUNT'] != -2]
                return df

            
            merged = process_after_market_hours_filtered_data(merged)
            merged = process_before_market_hours_filtered_data(merged)
            
            merged.rename(columns={'VOLUME' : 'VOLUME_IN_LOT'},inplace=True)
            merged = merged[merged['VOLUME_IN_LOT'] != 0]
            merged[['OPEN', 'HIGH', 'LOW', 'CLOSE']] = merged[['OPEN', 'HIGH', 'LOW', 'CLOSE']].round(2)
            merged[['OPEN', 'HIGH', 'LOW', 'CLOSE']] = merged[['OPEN', 'HIGH', 'LOW', 'CLOSE']].applymap(lambda x: '{:.2f}'.format(x))

            merged = merged[['DATE', 'DAY', 'TIME_FRAME', 'INSTRUMENT', 'EXPIRY_MONTH', 'EXPIRY_WEEK', 'SYMBOL', 'EXPIRY_DATE', 'EXPIRY_DAY', 'DAYS_TO_EXPIRY', 'STRIKE_PRICE', 'OPTION_TYPE', 'CANDLE_COUNT', 'TIME', 'OPEN', 'HIGH', 'LOW', 'CLOSE', 'LOT_SIZE', 'VOLUME_IN_LOT']].reset_index(drop=True)
            return [merged, error_rows]

        def format_eod(eod_df):
            eod_df.columns = eod_df.columns.str.upper()
            eod_df = eod_df[eod_df['TICKER'].str.startswith(('CRUDEOIL', 'NATURALGAS', 'SILVERM', 'SILVERMIC'))].reset_index(drop=True)
            eod_df = eod_df[~eod_df['TICKER'].str.endswith(('PE.MCX', 'CE.MCX'))].reset_index(drop=True)
            try:
                eod_df['DATE'] = pd.to_datetime(eod_df['DATE'], format="%d/%m/%Y")
            except:
                try:
                    eod_df['DATE'] = pd.to_datetime(eod_df['DATE'], format="%Y/%m/%d")
                except:
                    try:
                        eod_df['DATE'] = pd.to_datetime(eod_df['DATE'], format="%Y-%m-%d")
                    except:
                        eod_df['DATE'] = pd.to_datetime(eod_df['DATE'], format="%d-%m-%Y")


            def extract_symbol_expiry(ticker):
                current_date = np.unique(eod_df['DATE'])[0]
                threshold_date = pd.to_datetime("01-09-2024", format="%d-%m-%Y")
                if current_date >= threshold_date:
                    match_symbol = re.search(r'^(.*?)(\d{2})([A-Z]{3})(\d{2})FUT\.MCX$', ticker)
                    match_expiry = re.search(r"(\d{2})([A-Z]{3}\d{2})FUT\.MCX$", ticker)
                else:
                    match_symbol = re.search(r'^(.*?)(\d{2})([A-Z]{3})FUT\.MCX$', ticker)
                    match_expiry = re.search(r'(\d{2})([A-Z]{3})FUT\.MCX$', ticker)
                
                if match_symbol:
                    symbol = match_symbol.group(1)  # Extract symbol
                else:
                    print(ticker, "SYMBOL NOT MATCHED")
                    sys.exit()
                    
                if match_expiry:
                    expiry = match_expiry.group(1) + match_expiry.group(2)  # Combine expiry year and month
                else:
                    print(ticker, "EXPIRY NOT MATCHED")
                    sys.exit()
                
                return symbol, expiry

            # Apply the function to the 'TICKER' column
            eod_df[['SYMBOL', 'GFD_EXP_DATE']] = eod_df['TICKER'].apply(lambda x: pd.Series(extract_symbol_expiry(x)))
            eod_df = eod_df[eod_df['SYMBOL'].isin(['CRUDEOIL', 'NATURALGAS', 'SILVERM', 'SILVERMIC'])]
            eod_df = eod_df[['DATE', 'SYMBOL', 'GFD_EXP_DATE', 'OPEN', 'HIGH', 'LOW', 'CLOSE', 'VOLUME']]
            merged = pd.merge(eod_df, reference_file, how="left", left_on=['DATE', 'SYMBOL', 'GFD_EXP_DATE'], right_on=['DATE', 'SYMBOL', 'GFD_EXP_DATE'], indicator=True)
            error_rows = merged[merged['_merge'] != "both"]
            merged = merged[merged['_merge'] == "both"].drop_duplicates()
            merged['DAY'] = merged['DATE'].dt.day_name().str.upper()
            merged['TIME_FRAME'] = "EOD"
            merged['INSTRUMENT'] = "FUT_MCX"
            merged['EXPIRY_WEEK'] = "XX"
            merged['EXPIRY_DAY'] = merged['EXPIRY_DATE'].dt.day_name().str.upper()
            merged['DAYS_TO_EXPIRY'] = (merged['EXPIRY_DATE'] - merged['DATE']).dt.days
            merged['STRIKE_PRICE'] = "XX"
            merged['OPTION_TYPE'] = "XX"
            merged['TIME'] = "XX"
        
            merged['CANDLE_COUNT'] = "XX"

            merged.rename(columns={'VOLUME' : 'VOLUME_IN_LOT'},inplace=True)

            merged = merged[merged['VOLUME_IN_LOT'] != 0]

            merged[['OPEN', 'HIGH', 'LOW', 'CLOSE']] = merged[['OPEN', 'HIGH', 'LOW', 'CLOSE']].round(2)
            merged[['OPEN', 'HIGH', 'LOW', 'CLOSE']] = merged[['OPEN', 'HIGH', 'LOW', 'CLOSE']].applymap(lambda x: '{:.2f}'.format(x))

            merged = merged[['DATE', 'DAY', 'TIME_FRAME', 'INSTRUMENT', 'EXPIRY_MONTH', 'EXPIRY_WEEK', 'SYMBOL', 'EXPIRY_DATE', 'EXPIRY_DAY', 'DAYS_TO_EXPIRY', 'STRIKE_PRICE', 'OPTION_TYPE', 'CANDLE_COUNT', 'TIME', 'OPEN', 'HIGH', 'LOW', 'CLOSE', 'LOT_SIZE', 'VOLUME_IN_LOT']].reset_index(drop=True)
            return merged, error_rows

        def format_rbt(eod_df,min_df):
            min_df = min_df.groupby(['DATE','SYMBOL','EXPIRY_DATE']).agg(MIN_VOLUME=('VOLUME_IN_LOT' , 'sum')).reset_index()
            eod_df = eod_df[['DATE','SYMBOL','EXPIRY_DATE','VOLUME_IN_LOT']]


            merged = pd.merge(eod_df,min_df, how='left', indicator=True)
            merged['VOLUME_DIFF'] = abs(merged['VOLUME_IN_LOT'] - merged['MIN_VOLUME'])

            check = None

            check = "T" if (merged[merged['_merge'] != "both"].empty) and (merged['VOLUME_IN_LOT'] == merged['MIN_VOLUME']).all() else "F"
            return merged,check
        
        def final_merge(min_df, eod_df):
            try:
                min_df['DATE'] = pd.to_datetime(min_df['DATE'], format="%Y-%m-%d")
            except:
                min_df['DATE'] = pd.to_datetime(min_df['DATE'], format="%d-%m-%Y")

            try:
                min_df['EXPIRY_DATE'] = pd.to_datetime(min_df['EXPIRY_DATE'], format="%Y-%m-%d")
            except:
                min_df['EXPIRY_DATE'] = pd.to_datetime(min_df['EXPIRY_DATE'], format="%d-%m-%Y")
            
            try:
                eod_df['DATE'] = pd.to_datetime(eod_df['DATE'], format="%Y-%m-%d")
            except:
                eod_df['DATE'] = pd.to_datetime(eod_df['DATE'], format="%d-%m-%Y")

            try:
                eod_df['EXPIRY_DATE'] = pd.to_datetime(eod_df['EXPIRY_DATE'], format="%Y-%m-%d")
            except:
                eod_df['EXPIRY_DATE'] = pd.to_datetime(eod_df['EXPIRY_DATE'], format="%d-%m-%Y")

            min_df['TIME'] = pd.to_datetime(min_df['TIME'], format="%H:%M:%S").dt.time
            min_df['CANDLE_COUNT'] = min_df['CANDLE_COUNT'].astype(str).str.zfill(3)
            final = pd.concat([min_df, eod_df], ignore_index=True)
            final['DATE'] = final['DATE'].dt.strftime("%Y-%m-%d")
            final['EXPIRY_DATE'] = final['EXPIRY_DATE'].dt.strftime("%Y-%m-%d")
            final['CANDLE_COUNT'] = np.where(final['CANDLE_COUNT'] == "XX", "811", final['CANDLE_COUNT'])
            final['CANDLE_COUNT'] = final['CANDLE_COUNT'].astype(int)
            final['TICKER'] = final['INSTRUMENT'] + final['SYMBOL'] + final['EXPIRY_DATE'] + final['STRIKE_PRICE'].astype(str) + final['OPTION_TYPE']
            final = final.sort_values(['TICKER', 'CANDLE_COUNT'], ascending=[True, True])
            final.drop(columns=['TICKER'], inplace=True)
            final['CANDLE_COUNT'] = np.where(final['CANDLE_COUNT'] == 811, "XX", final['CANDLE_COUNT'])
            final['CLOSE_SH_1'] = final['CLOSE'].shift(1)
            final['CLOSE'] = np.where(final['TIME_FRAME'] == "EOD", final['CLOSE_SH_1'], final['CLOSE'])
            final.drop(columns=['CLOSE_SH_1'],inplace=True)
            final['CUMMULATIVE_VOLUME'] = final['CUMMULATIVE_VOLUME'].fillna(method="ffill")
            return final            

        for file in os.listdir(raw):
            file_path = os.path.join(raw, file)
            if os.path.isfile(file_path):
                new_file_name = file.upper()
                new_file_path = os.path.join(raw, new_file_name)
                os.rename(file_path, new_file_path)

        all_dates = set([str(x[-12:-4]) for x in os.listdir(raw)])
        
        for file in list(all_dates):
            if not file.endswith(valid_files):
                continue
            print(file)
            min_df = pd.read_csv(os.path.join(raw,f"GFDLMCX_CONTRACT_{file}.csv"))
            eod_df = pd.read_csv(os.path.join(raw,f"GFDLMCX_CONTRACT_EOD_{file}.csv"))

            [formatted_min, error_rows_min] = format_min(min_df)
            formatted_min, formatted_3min = mcx_min(formatted_min.copy())            
            formatted_min.to_csv(os.path.join(formatted_min_path, f"MCX_1_MIN_{file}.csv"), index=False)
            # formatted_3min.to_csv(os.path.join(three_min_path, f"MCX_3_MIN_{file}.csv"), index=False)
            if not error_rows_min.empty:
                error_rows_min.to_csv(os.path.join(error_path_min_path,f"MCX_ERROR_{file}.csv"), index=False)
            print("1min copleted")

            [formatted_eod,error_rows_eod] = format_eod(eod_df)
            formatted_eod.to_csv(os.path.join(formatted_eod_path, f"MCX_EOD_{file}.csv"), index=False)
            if not error_rows_eod.empty:
                error_rows_eod.to_csv(os.path.join(error_path_eod_path,f"MCX_ERROR_{file}.csv"), index=False)
            print("eod copleted")

            formatted_rbt,check = format_rbt(formatted_eod,formatted_min)
            formatted_rbt.to_csv(os.path.join(rbt_path,f"RBT_MCX_{file}_{check}.csv"),index=False)
            print("rbt_completed")

            if check == "T":
                final_merged = final_merge(formatted_min, formatted_eod)
                final_merged.to_csv(os.path.join(merged_path,f"MCX_1M_{datetime.strptime(file, "%d%m%Y").strftime("%Y%m%d")}.csv"), index=False)
                          
        messagebox.showinfo("Success", "Files processed and saved successfully.")
    
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred while processing the files: {str(e)}")

root = tk.Tk()
root.title("MCX FORMATTER")

root.minsize(600, 300)
root.resizable(False, False)

raw_path = tk.StringVar()

label = tk.Label(root, text="Select Raw Data Folder:")
label.pack(pady=(20, 10))  

frame = tk.Frame(root)
frame.pack(pady=(0, 20))  

entry = tk.Entry(frame, textvariable=raw_path, width=40)
entry.pack(side="left", padx=(0, 10))  

browse_button = tk.Button(frame, text="Browse", command=browse_folder)
browse_button.pack(side="left")

dropdown_frame = tk.Frame(root)
dropdown_frame.pack(pady=(10, 5)) 

year_label = tk.Label(dropdown_frame, text="Select Year:")
year_label.pack(side="left", padx=(0, 10))  

year_combobox = ttk.Combobox(dropdown_frame, values=[str(year) for year in range(2024, 2031)], width=10)
year_combobox.set("2025")  
year_combobox.pack(side="left", padx=(0, 20)) 

month_label = tk.Label(dropdown_frame, text="Select Month:")
month_label.pack(side="left", padx=(0, 10))  

month_combobox = ttk.Combobox(dropdown_frame, values=[f"{month:02d}" for month in range(1, 13)], width=10)
month_combobox.set("08")  
month_combobox.pack(side="left")

format_button = tk.Button(root, text="Start Formatting", command=format_data)
format_button.pack(pady=(20, 10))  

info_label = tk.Label(root, text="Please avoid dragging the app while it is in the process of formatting.", font=("Arial", 10, "italic"))
info_label.pack(pady=(10, 20))  
root.mainloop()
