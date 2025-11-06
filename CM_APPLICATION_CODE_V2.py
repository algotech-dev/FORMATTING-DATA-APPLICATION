import os
import pandas as pd
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import numpy as np
from datetime import datetime, time, timedelta
import logging
import sys
import warnings
warnings.filterwarnings("ignore")


candleSequenceMap = {
    time(9, 15, 59): 1,
    time(9, 16, 59): 2,
    time(9, 17, 59): 3,
    time(9, 18, 59): 4,
    time(9, 19, 59): 5,
    time(9, 20, 59): 6,
    time(9, 21, 59): 7,
    time(9, 22, 59): 8,
    time(9, 23, 59): 9,
    time(9, 24, 59): 10,
    time(9, 25, 59): 11,
    time(9, 26, 59): 12,
    time(9, 27, 59): 13,
    time(9, 28, 59): 14,
    time(9, 29, 59): 15,
    time(9, 30, 59): 16,
    time(9, 31, 59): 17,
    time(9, 32, 59): 18,
    time(9, 33, 59): 19,
    time(9, 34, 59): 20,
    time(9, 35, 59): 21,
    time(9, 36, 59): 22,
    time(9, 37, 59): 23,
    time(9, 38, 59): 24,
    time(9, 39, 59): 25,
    time(9, 40, 59): 26,
    time(9, 41, 59): 27,
    time(9, 42, 59): 28,
    time(9, 43, 59): 29,
    time(9, 44, 59): 30,
    time(9, 45, 59): 31,
    time(9, 46, 59): 32,
    time(9, 47, 59): 33,
    time(9, 48, 59): 34,
    time(9, 49, 59): 35,
    time(9, 50, 59): 36,
    time(9, 51, 59): 37,
    time(9, 52, 59): 38,
    time(9, 53, 59): 39,
    time(9, 54, 59): 40,
    time(9, 55, 59): 41,
    time(9, 56, 59): 42,
    time(9, 57, 59): 43,
    time(9, 58, 59): 44,
    time(9, 59, 59): 45,
    time(10, 0, 59): 46,
    time(10, 1, 59): 47,
    time(10, 2, 59): 48,
    time(10, 3, 59): 49,
    time(10, 4, 59): 50,
    time(10, 5, 59): 51,
    time(10, 6, 59): 52,
    time(10, 7, 59): 53,
    time(10, 8, 59): 54,
    time(10, 9, 59): 55,
    time(10, 10, 59): 56,
    time(10, 11, 59): 57,
    time(10, 12, 59): 58,
    time(10, 13, 59): 59,
    time(10, 14, 59): 60,
    time(10, 15, 59): 61,
    time(10, 16, 59): 62,
    time(10, 17, 59): 63,
    time(10, 18, 59): 64,
    time(10, 19, 59): 65,
    time(10, 20, 59): 66,
    time(10, 21, 59): 67,
    time(10, 22, 59): 68,
    time(10, 23, 59): 69,
    time(10, 24, 59): 70,
    time(10, 25, 59): 71,
    time(10, 26, 59): 72,
    time(10, 27, 59): 73,
    time(10, 28, 59): 74,
    time(10, 29, 59): 75,
    time(10, 30, 59): 76,
    time(10, 31, 59): 77,
    time(10, 32, 59): 78,
    time(10, 33, 59): 79,
    time(10, 34, 59): 80,
    time(10, 35, 59): 81,
    time(10, 36, 59): 82,
    time(10, 37, 59): 83,
    time(10, 38, 59): 84,
    time(10, 39, 59): 85,
    time(10, 40, 59): 86,
    time(10, 41, 59): 87,
    time(10, 42, 59): 88,
    time(10, 43, 59): 89,
    time(10, 44, 59): 90,
    time(10, 45, 59): 91,
    time(10, 46, 59): 92,
    time(10, 47, 59): 93,
    time(10, 48, 59): 94,
    time(10, 49, 59): 95,
    time(10, 50, 59): 96,
    time(10, 51, 59): 97,
    time(10, 52, 59): 98,
    time(10, 53, 59): 99,
    time(10, 54, 59): 100,
    time(10, 55, 59): 101,
    time(10, 56, 59): 102,
    time(10, 57, 59): 103,
    time(10, 58, 59): 104,
    time(10, 59, 59): 105,
    time(11, 0, 59): 106,
    time(11, 1, 59): 107,
    time(11, 2, 59): 108,
    time(11, 3, 59): 109,
    time(11, 4, 59): 110,
    time(11, 5, 59): 111,
    time(11, 6, 59): 112,
    time(11, 7, 59): 113,
    time(11, 8, 59): 114,
    time(11, 9, 59): 115,
    time(11, 10, 59): 116,
    time(11, 11, 59): 117,
    time(11, 12, 59): 118,
    time(11, 13, 59): 119,
    time(11, 14, 59): 120,
    time(11, 15, 59): 121,
    time(11, 16, 59): 122,
    time(11, 17, 59): 123,
    time(11, 18, 59): 124,
    time(11, 19, 59): 125,
    time(11, 20, 59): 126,
    time(11, 21, 59): 127,
    time(11, 22, 59): 128,
    time(11, 23, 59): 129,
    time(11, 24, 59): 130,
    time(11, 25, 59): 131,
    time(11, 26, 59): 132,
    time(11, 27, 59): 133,
    time(11, 28, 59): 134,
    time(11, 29, 59): 135,
    time(11, 30, 59): 136,
    time(11, 31, 59): 137,
    time(11, 32, 59): 138,
    time(11, 33, 59): 139,
    time(11, 34, 59): 140,
    time(11, 35, 59): 141,
    time(11, 36, 59): 142,
    time(11, 37, 59): 143,
    time(11, 38, 59): 144,
    time(11, 39, 59): 145,
    time(11, 40, 59): 146,
    time(11, 41, 59): 147,
    time(11, 42, 59): 148,
    time(11, 43, 59): 149,
    time(11, 44, 59): 150,
    time(11, 45, 59): 151,
    time(11, 46, 59): 152,
    time(11, 47, 59): 153,
    time(11, 48, 59): 154,
    time(11, 49, 59): 155,
    time(11, 50, 59): 156,
    time(11, 51, 59): 157,
    time(11, 52, 59): 158,
    time(11, 53, 59): 159,
    time(11, 54, 59): 160,
    time(11, 55, 59): 161,
    time(11, 56, 59): 162,
    time(11, 57, 59): 163,
    time(11, 58, 59): 164,
    time(11, 59, 59): 165,
    time(12, 0, 59): 166,
    time(12, 1, 59): 167,
    time(12, 2, 59): 168,
    time(12, 3, 59): 169,
    time(12, 4, 59): 170,
    time(12, 5, 59): 171,
    time(12, 6, 59): 172,
    time(12, 7, 59): 173,
    time(12, 8, 59): 174,
    time(12, 9, 59): 175,
    time(12, 10, 59): 176,
    time(12, 11, 59): 177,
    time(12, 12, 59): 178,
    time(12, 13, 59): 179,
    time(12, 14, 59): 180,
    time(12, 15, 59): 181,
    time(12, 16, 59): 182,
    time(12, 17, 59): 183,
    time(12, 18, 59): 184,
    time(12, 19, 59): 185,
    time(12, 20, 59): 186,
    time(12, 21, 59): 187,
    time(12, 22, 59): 188,
    time(12, 23, 59): 189,
    time(12, 24, 59): 190,
    time(12, 25, 59): 191,
    time(12, 26, 59): 192,
    time(12, 27, 59): 193,
    time(12, 28, 59): 194,
    time(12, 29, 59): 195,
    time(12, 30, 59): 196,
    time(12, 31, 59): 197,
    time(12, 32, 59): 198,
    time(12, 33, 59): 199,
    time(12, 34, 59): 200,
    time(12, 35, 59): 201,
    time(12, 36, 59): 202,
    time(12, 37, 59): 203,
    time(12, 38, 59): 204,
    time(12, 39, 59): 205,
    time(12, 40, 59): 206,
    time(12, 41, 59): 207,
    time(12, 42, 59): 208,
    time(12, 43, 59): 209,
    time(12, 44, 59): 210,
    time(12, 45, 59): 211,
    time(12, 46, 59): 212,
    time(12, 47, 59): 213,
    time(12, 48, 59): 214,
    time(12, 49, 59): 215,
    time(12, 50, 59): 216,
    time(12, 51, 59): 217,
    time(12, 52, 59): 218,
    time(12, 53, 59): 219,
    time(12, 54, 59): 220,
    time(12, 55, 59): 221,
    time(12, 56, 59): 222,
    time(12, 57, 59): 223,
    time(12, 58, 59): 224,
    time(12, 59, 59): 225,
    time(13, 0, 59): 226,
    time(13, 1, 59): 227,
    time(13, 2, 59): 228,
    time(13, 3, 59): 229,
    time(13, 4, 59): 230,
    time(13, 5, 59): 231,
    time(13, 6, 59): 232,
    time(13, 7, 59): 233,
    time(13, 8, 59): 234,
    time(13, 9, 59): 235,
    time(13, 10, 59): 236,
    time(13, 11, 59): 237,
    time(13, 12, 59): 238,
    time(13, 13, 59): 239,
    time(13, 14, 59): 240,
    time(13, 15, 59): 241,
    time(13, 16, 59): 242,
    time(13, 17, 59): 243,
    time(13, 18, 59): 244,
    time(13, 19, 59): 245,
    time(13, 20, 59): 246,
    time(13, 21, 59): 247,
    time(13, 22, 59): 248,
    time(13, 23, 59): 249,
    time(13, 24, 59): 250,
    time(13, 25, 59): 251,
    time(13, 26, 59): 252,
    time(13, 27, 59): 253,
    time(13, 28, 59): 254,
    time(13, 29, 59): 255,
    time(13, 30, 59): 256,
    time(13, 31, 59): 257,
    time(13, 32, 59): 258,
    time(13, 33, 59): 259,
    time(13, 34, 59): 260,
    time(13, 35, 59): 261,
    time(13, 36, 59): 262,
    time(13, 37, 59): 263,
    time(13, 38, 59): 264,
    time(13, 39, 59): 265,
    time(13, 40, 59): 266,
    time(13, 41, 59): 267,
    time(13, 42, 59): 268,
    time(13, 43, 59): 269,
    time(13, 44, 59): 270,
    time(13, 45, 59): 271,
    time(13, 46, 59): 272,
    time(13, 47, 59): 273,
    time(13, 48, 59): 274,
    time(13, 49, 59): 275,
    time(13, 50, 59): 276,
    time(13, 51, 59): 277,
    time(13, 52, 59): 278,
    time(13, 53, 59): 279,
    time(13, 54, 59): 280,
    time(13, 55, 59): 281,
    time(13, 56, 59): 282,
    time(13, 57, 59): 283,
    time(13, 58, 59): 284,
    time(13, 59, 59): 285,
    time(14, 0, 59): 286,
    time(14, 1, 59): 287,
    time(14, 2, 59): 288,
    time(14, 3, 59): 289,
    time(14, 4, 59): 290,
    time(14, 5, 59): 291,
    time(14, 6, 59): 292,
    time(14, 7, 59): 293,
    time(14, 8, 59): 294,
    time(14, 9, 59): 295,
    time(14, 10, 59): 296,
    time(14, 11, 59): 297,
    time(14, 12, 59): 298,
    time(14, 13, 59): 299,
    time(14, 14, 59): 300,
    time(14, 15, 59): 301,
    time(14, 16, 59): 302,
    time(14, 17, 59): 303,
    time(14, 18, 59): 304,
    time(14, 19, 59): 305,
    time(14, 20, 59): 306,
    time(14, 21, 59): 307,
    time(14, 22, 59): 308,
    time(14, 23, 59): 309,
    time(14, 24, 59): 310,
    time(14, 25, 59): 311,
    time(14, 26, 59): 312,
    time(14, 27, 59): 313,
    time(14, 28, 59): 314,
    time(14, 29, 59): 315,
    time(14, 30, 59): 316,
    time(14, 31, 59): 317,
    time(14, 32, 59): 318,
    time(14, 33, 59): 319,
    time(14, 34, 59): 320,
    time(14, 35, 59): 321,
    time(14, 36, 59): 322,
    time(14, 37, 59): 323,
    time(14, 38, 59): 324,
    time(14, 39, 59): 325,
    time(14, 40, 59): 326,
    time(14, 41, 59): 327,
    time(14, 42, 59): 328,
    time(14, 43, 59): 329,
    time(14, 44, 59): 330,
    time(14, 45, 59): 331,
    time(14, 46, 59): 332,
    time(14, 47, 59): 333,
    time(14, 48, 59): 334,
    time(14, 49, 59): 335,
    time(14, 50, 59): 336,
    time(14, 51, 59): 337,
    time(14, 52, 59): 338,
    time(14, 53, 59): 339,
    time(14, 54, 59): 340,
    time(14, 55, 59): 341,
    time(14, 56, 59): 342,
    time(14, 57, 59): 343,
    time(14, 58, 59): 344,
    time(14, 59, 59): 345,
    time(15, 0, 59): 346,
    time(15, 1, 59): 347,
    time(15, 2, 59): 348,
    time(15, 3, 59): 349,
    time(15, 4, 59): 350,
    time(15, 5, 59): 351,
    time(15, 6, 59): 352,
    time(15, 7, 59): 353,
    time(15, 8, 59): 354,
    time(15, 9, 59): 355,
    time(15, 10, 59): 356,
    time(15, 11, 59): 357,
    time(15, 12, 59): 358,
    time(15, 13, 59): 359,
    time(15, 14, 59): 360,
    time(15, 15, 59): 361,
    time(15, 16, 59): 362,
    time(15, 17, 59): 363,
    time(15, 18, 59): 364,
    time(15, 19, 59): 365,
    time(15, 20, 59): 366,
    time(15, 21, 59): 367,
    time(15, 22, 59): 368,
    time(15, 23, 59): 369,
    time(15, 24, 59): 370,
    time(15, 25, 59): 371,
    time(15, 26, 59): 372,
    time(15, 27, 59): 373,
    time(15, 28, 59): 374,
    time(15, 29, 59): 375,
}


def browse_folder():
    folder_path = filedialog.askdirectory(title="Select Raw Data Folder")
    raw_path.set(folder_path)


def format_data():
    raw = raw_path.get()

    # Check if raw folder exists
    if not os.path.exists(raw):
        messagebox.showerror("Error", "Selected folder does not exist.")
        return

    try:
        active_file_date = ""
        # Get the parent directory by moving one level up
        parent_directory = os.path.dirname(raw)
        
        parent_directory = os.path.dirname(raw)
        
        # Create each directory separately
        formatted_stocks_min_path = os.path.join(parent_directory, "FORMATTED", "STOCKS_1_MIN")
        formatted_indices_min_path = os.path.join(parent_directory, "FORMATTED", "INDICES_1_MIN")
        formatted_stocks_eod_path = os.path.join(parent_directory, "FORMATTED", "STOCKS_EOD")
        formatted_indices_eod_path = os.path.join(parent_directory, "FORMATTED", "INDICES_EOD")
        formatted_rbt_stocks_path = os.path.join(parent_directory, "FORMATTED", "RBT_STOCKS")
        formatted_rbt_indices_path = os.path.join(parent_directory, "FORMATTED", "RBT_INDICES")
        merged_indices_path = os.path.join(parent_directory, "FORMATTED", "MERGED_IDX")
        merged_stocks_path = os.path.join(parent_directory, "FORMATTED", "MERGED_STK")

        # Create the directories
        os.makedirs(formatted_stocks_min_path, exist_ok=True)
        os.makedirs(formatted_indices_min_path, exist_ok=True)
        os.makedirs(formatted_stocks_eod_path, exist_ok=True)
        os.makedirs(formatted_indices_eod_path, exist_ok=True)
        os.makedirs(formatted_rbt_stocks_path, exist_ok=True)
        os.makedirs(formatted_rbt_indices_path, exist_ok=True)
        os.makedirs(merged_indices_path, exist_ok=True)
        os.makedirs(merged_stocks_path, exist_ok=True)

        print(f"Created directory: {formatted_stocks_min_path}")
        print(f"Created directory: {formatted_indices_min_path}")
        print(f"Created directory: {formatted_stocks_eod_path}")
        print(f"Created directory: {formatted_indices_eod_path}")
        print(f"Created directory: {formatted_rbt_stocks_path}")
        print(f"Created directory: {formatted_rbt_indices_path}")

        if getattr(sys, 'frozen', False):
            # If running from an executable, get the path to the directory containing the exe
            base_path = sys._MEIPASS
        else:
            # If running from a script, use the current working directory
            base_path = os.path.dirname(os.path.abspath(__file__))

        # Path to CSV files relative to the executable's location
        n50_list = os.path.join(base_path, "NIFTY_50_LIST.csv")
        etf_list = os.path.join(base_path, "ETF_LIST.csv")

        n50_df = pd.read_csv(n50_list)
        etf_df = pd.read_csv(etf_list)

        try:
            n50_df['DATE'] = pd.to_datetime(n50_df['DATE'], format="%d-%m-%Y")
        except:
            n50_df['DATE'] = pd.to_datetime(n50_df['DATE'], format="%Y-%m-%d")

        try:
            etf_df['DATE'] = pd.to_datetime(etf_df['DATE'], format="%d-%m-%Y")
        except:
            etf_df['DATE'] = pd.to_datetime(etf_df['DATE'], format="%Y-%m-%d")

        selected_year = year_combobox.get()  # Get the selected year from the dropdown
        selected_month = month_combobox.get()  # Get the selected month from the dropdown
        valid_files = f"{selected_month}{selected_year}"

        etf_temp = etf_df[(etf_df['DATE'].dt.month == int(selected_month)) & (etf_df['DATE'].dt.year == int(selected_year))]
        n50_temp = n50_df[(n50_df['DATE'].dt.month == int(selected_month)) & (n50_df['DATE'].dt.year == int(selected_year))]
        
        if etf_temp.empty or n50_temp.empty:
            print("No data found for the selected month and year.")
            print("updating reference files...")
            print(parent_directory)
            pd_files = os.path.join(parent_directory, "BHAV")
            new_n50_df = []
            new_etf_df = []
            for file in os.listdir(pd_files):
                print(file)
                df = pd.read_csv(os.path.join(pd_files, file))
                temp = df[df['SECURITY'] == "NIFTY 50 Sec"].index[0]
                n50df = df[temp+1: temp+51]
                n50df['DATE'] = datetime.strptime(file[2:8], "%d%m%y")
                n50df = n50df[['DATE', 'SYMBOL']].reset_index(drop=True)
                new_n50_df.append(n50df)

                temp = df[df['SECURITY'] == "EXCHANGE TRADED FUND"].index[0]
                etf_df = df[temp+1:]
                etf_df['DATE'] = datetime.strptime(file[2:8], "%d%m%y")
                etf_df = etf_df[['DATE', 'SYMBOL']].reset_index(drop=True)
                new_etf_df.append(etf_df)
            new_n50_df = pd.concat(new_n50_df,ignore_index=True)
            new_etf_df = pd.concat(new_etf_df,ignore_index=True)
            n50_df = pd.concat([n50_df, new_n50_df], ignore_index=True)
            etf_df = pd.concat([etf_df, new_etf_df], ignore_index=True)
            if not new_n50_df.empty:
                new_n50_df.to_csv(n50_list, mode='a', header=False, index=False)
                print(f"Appended new NIFTY 50 data to {n50_list}")

            if not new_etf_df.empty:
                new_etf_df.to_csv(etf_list, mode='a', header=False, index=False)
                print(f"Appended new ETF data to {etf_list}")

        etf_temp = etf_df[(etf_df['DATE'].dt.month == int(selected_month)) & (etf_df['DATE'].dt.year == int(selected_year))]
        n50_temp = n50_df[(n50_df['DATE'].dt.month == int(selected_month)) & (n50_df['DATE'].dt.year == int(selected_year))]

        if etf_temp.empty or n50_temp.empty:
            messagebox.showerror("Error", "Please add bhav copy files for the selected month and year.")
            return
        
        for file in os.listdir(raw):
            file_path = os.path.join(raw, file)
            if os.path.isfile(file_path):
                new_file_name = file.upper()
                new_file_path = os.path.join(raw, new_file_name)
                os.rename(file_path, new_file_path)

        def format_stock_min(df):
            df = df[df.columns[df.columns.str.contains('^Unnamed') == False]]
            df.columns = ["TICKER", 'DATE', 'TIME', 'OPEN', 'HIGH', 'LOW', 'CLOSE', 'VOLUME', 'OPEN_INTEREST']    
            df = df[df['TICKER'].str.count(r'\.') == 1]
            df['SYMBOL'] = df['TICKER'].str.split('.').str[0]
            
            try:
                df['DATE'] = pd.to_datetime(df['DATE'], format="%d/%m/%Y")
            except:
                try:
                    df['DATE'] = pd.to_datetime(df['DATE'],  format="%Y/%m/%d")
                except:
                    try:
                        df['DATE'] = pd.to_datetime(df['DATE'],  format="%Y-%m-%d")
                    except:
                        df['DATE'] = pd.to_datetime(df['DATE'],  format="%d-%m-%Y")

            df['TIME'] = pd.to_datetime(df['TIME'], format='%H:%M:%S').dt.time
            df = df[df['TIME'] >= pd.to_datetime('09:15:59').time()].reset_index(drop=True)

            df['CANDLE_COUNT'] = df['TIME'].map(candleSequenceMap).fillna(-1).astype(int)
            date = np.unique(df['DATE'])[0]
            df['CATEGORY'] = np.where(df['SYMBOL'].isin(n50_df.query('DATE==@date')['SYMBOL']), 'N50', 'XX')
            df['CATEGORY'] = np.where((df['SYMBOL'].isin(etf_df.query('DATE==@date')['SYMBOL'])) & (df['CATEGORY']=='XX'), 'ETF', df['CATEGORY'])
            after_mark_hours_data = df[df['CANDLE_COUNT'] == -1]
            after_mark_hours_volume = after_mark_hours_data.groupby('SYMBOL').agg({'VOLUME' : 'sum'}).reset_index()
            df = df[df['CANDLE_COUNT'] != -1]

            last_index = df.groupby('SYMBOL').apply(lambda x: x.index[-1])
            last_index_df = last_index.reset_index(name='last_index')[['SYMBOL', 'last_index']]
            last_index_with_volume = pd.merge(last_index_df, after_mark_hours_volume, on='SYMBOL', how='left')
            last_index_with_volume = last_index_with_volume[~last_index_with_volume['VOLUME'].isna()]
            # Create a mapping of last indices to the after-market volumes
            last_index_to_volume = dict(zip(last_index_with_volume['last_index'], last_index_with_volume['VOLUME']))

            # Update the VOLUME column using numpy where condition for the last index of each symbol
            df['VOLUME'] = np.where(df.index.isin(last_index_to_volume.keys()), 
                                    df['VOLUME'] + df.index.map(last_index_to_volume), 
                                    df['VOLUME'])
            df['SERIAL_NO'] = df['SYMBOL'].factorize()[0] + 1
            df['DAY'] = df['DATE'].dt.day_name().str.upper()  
            df['TIME_FRAME'] = "1_MIN"
            df = df[['DATE', 'DAY', 'TIME_FRAME', 'CATEGORY', 'SYMBOL', 'CANDLE_COUNT', 'TIME', 'OPEN', 'HIGH', 'LOW', 'CLOSE', 'VOLUME']].reset_index(drop=True)
            return df
            
        def format_indices_min(indices):
            indices = indices[indices.columns[indices.columns.str.contains('^Unnamed') == False]]
            indices.columns = ["TICKER", 'DATE', 'TIME', 'OPEN', 'HIGH', 'LOW', 'CLOSE', 'VOLUME', 'OPEN_INTEREST'] 
            try:
                indices['DATE'] = pd.to_datetime(indices['DATE'], format="%d/%m/%Y")
            except:
                try:
                    indices['DATE'] = pd.to_datetime(indices['DATE'],  format="%Y/%m/%d")
                except:
                    try:
                        indices['DATE'] = pd.to_datetime(indices['DATE'],  format="%Y-%m-%d")
                    except:
                        indices['DATE'] = pd.to_datetime(indices['DATE'],  format="%d-%m-%Y")
            indices['TIME'] = pd.to_datetime(indices['TIME'], format="%H:%M:%S").dt.time
            indices = indices[indices['TICKER'].str.count(r"\.") == 1]
            indices = indices[indices['TIME'] >= pd.to_datetime("09:15:59").time()]
            indices = indices[indices['TIME'] <= pd.to_datetime("15:29:59").time()]
            indices['CANDLE_COUNT'] = indices['TIME'].map(candleSequenceMap).fillna(-1).astype(int)
            indices['SYMBOL'] = indices['TICKER'].str.split(".").str[0]
            indices['CATEGORY'] = "XX"
            indices['VOLUME'] = "XXXX"
            date = np.unique(indices['DATE'])[0]
            # indices = indices[indices['SYMBOL'].isin(indices_ref_file.query('DATE==@date')['SYMBOL'])]
            indices = indices[~indices['SYMBOL'].str.endswith("TEST")]

            indices['SERIAL_NO'] = indices['SYMBOL'].factorize()[0] + 1
            indices['DAY'] = pd.to_datetime(indices['DATE']).dt.day_name().str.upper()  
            indices['TIME_FRAME'] = "1_MIN"
            indices = indices[['DATE', 'DAY', 'TIME_FRAME', 'CATEGORY', 'SYMBOL', 'CANDLE_COUNT', 'TIME', 'OPEN', 'HIGH', 'LOW', 'CLOSE', 'VOLUME']].reset_index(drop=True)
            return indices

        def format_stock_eod(df):
            df.columns = [x.upper() for x in df.columns]
            df = df[df['TICKER'].str.count(r'\.') == 1]
            try:
                df['DATE'] = pd.to_datetime(df['DATE'], format="%d/%m/%Y")  
            except:
                try:
                    df['DATE'] = pd.to_datetime(df['DATE'], format="%Y-%m-%d")
                except:
                    try:
                        df['DATE'] = pd.to_datetime(df['DATE'], format="%d-%m-%Y")
                    except:
                        df['DATE'] = pd.to_datetime(df['DATE'], format="%Y/%m/%d")
            df['DAY'] = df['DATE'].dt.day_name().str.upper()
            df['TIME_FRAME'] = "EOD"
            df['SYMBOL'] = df['TICKER'].str.split(".").str[0]
            df['CATEGORY'] = np.where(df['SYMBOL'].isin(n50_df[n50_df['DATE'] == df['DATE'].iloc[0]]['SYMBOL']), "N50", "XX")
            df['CATEGORY'] = np.where(df['SYMBOL'].isin(etf_df[etf_df['DATE'] == df['DATE'].iloc[0]]['SYMBOL']), "ETF", df['CATEGORY'])
            df['CANDLE_COUNT'] = "XX"
            df['TIME'] = "XX"
            df = df[['DATE', 'DAY', 'TIME_FRAME', 'CATEGORY', 'SYMBOL', 'CANDLE_COUNT', "TIME", "OPEN",	"HIGH",	"LOW", "CLOSE", "VOLUME"]].reset_index(drop=True)
            return df

        def format_indices_eod(df):
            df.columns = [x.upper() for x in df.columns]
            df = df[df['TICKER'].str.count(r'\.') == 1]
            
            try:
                df['DATE'] = pd.to_datetime(df['DATE'], format="%d/%m/%Y")  
            except:
                try:
                    df['DATE'] = pd.to_datetime(df['DATE'], format="%Y-%m-%d")
                except:
                    try:
                        df['DATE'] = pd.to_datetime(df['DATE'], format="%d-%m-%Y")
                    except:
                        df['DATE'] = pd.to_datetime(df['DATE'], format="%Y/%m/%d")
            df['DAY'] = df['DATE'].dt.day_name().str.upper()
            df['TIME_FRAME'] = "EOD"
            
            df['SYMBOL'] = df['TICKER'].str.split(".").str[0]
            df['CATEGORY'] = "XX"
            df['CANDLE_COUNT'] = "XX"
            df['TIME'] = "XX"
            df['VOLUME'] = "XXXX"
            df = df[~df['SYMBOL'].str.endswith("NSETEST")]
            df = df[['DATE', 'DAY', 'TIME_FRAME', 'CATEGORY', 'SYMBOL', 'CANDLE_COUNT', "TIME", "OPEN",	"HIGH",	"LOW", "CLOSE", "VOLUME"]].reset_index(drop=True)
            return df

        def rbt_stocks(min_df, eod_df):
            min_df = min_df.groupby('SYMBOL').agg(CANDLE=('TIME', 'count'), SUM_VOLUME=('VOLUME', 'sum')).reset_index()

            merged = pd.merge(eod_df,min_df, how="outer", left_on=['SYMBOL'],  right_on=['SYMBOL'], indicator=True)
            merged.drop(columns=['CANDLE_COUNT'], inplace=True)
            merged.rename(columns={'CANDLE' : "CANDLE_COUNT"}, inplace=True)
            merged = merged[['DATE', 'CATEGORY', 'SYMBOL', "VOLUME", 'CANDLE_COUNT', 'SUM_VOLUME', '_merge']]
            merged['VOLUME_DIFF'] = abs(merged['VOLUME'] - merged['SUM_VOLUME'])

            check = "T" if (merged[merged['_merge'] != "both"].empty) and (merged['VOLUME'] == merged['SUM_VOLUME']).all() else "F"
            return merged,check

        def rbt_indices(min_df, eod_df):
            min_df = min_df.groupby('SYMBOL').agg(CANDLE=('TIME', 'count')).reset_index()

            merged = pd.merge(eod_df,min_df, how="outer", left_on=['SYMBOL'],  right_on=['SYMBOL'], indicator=True)
            merged.drop(columns=['CANDLE_COUNT'], inplace=True)
            merged.rename(columns={'CANDLE' : "CANDLE_COUNT"}, inplace=True)
            merged = merged[['DATE', 'CATEGORY', 'SYMBOL', "VOLUME", 'CANDLE_COUNT', '_merge']]

            check = "T" if (merged[merged['_merge'] != "both"].empty)  else "F"
            return merged,check
        
        def merge_stocks(min_df, eod_df):
            merged = pd.concat([min_df,eod_df],ignore_index=True)
            merged = merged[['DATE', 'DAY', 'TIME_FRAME', 'CATEGORY', 'SYMBOL', 'CANDLE_COUNT', 'TIME', 'OPEN', 'HIGH', 'LOW', 'CLOSE', 'VOLUME', "CUMMULATIVE_VOLUME"]]
            sorted_df = merged.sort_values(['SYMBOL', 'CANDLE_COUNT'], ascending=True)
            sorted_df['DATE'] = sorted_df['DATE'].dt.date
            sorted_df['CLOSE_SH_1'] = sorted_df['CLOSE'].shift(1)
            sorted_df['CLOSE'] = np.where(sorted_df['TIME_FRAME'] == "EOD", sorted_df['CLOSE_SH_1'], sorted_df['CLOSE'])
            sorted_df.drop(columns=['CLOSE_SH_1'],inplace=True)
            sorted_df["CUMMULATIVE_VOLUME"] = sorted_df["CUMMULATIVE_VOLUME"].fillna(method='ffill')
            return sorted_df
        
        def merge_indices(min_df, eod_df):
            merged = pd.concat([min_df,eod_df],ignore_index=True)
            merged = merged[['DATE', 'DAY', 'TIME_FRAME', 'CATEGORY', 'SYMBOL', 'CANDLE_COUNT', 'TIME', 'OPEN', 'HIGH', 'LOW', 'CLOSE', 'VOLUME', "CUMMULATIVE_VOLUME"]]
            sorted_df = merged.sort_values(['SYMBOL', 'CANDLE_COUNT'], ascending=True)
            sorted_df['DATE'] = sorted_df['DATE'].dt.date
            sorted_df['CLOSE_SH_1'] = sorted_df['CLOSE'].shift(1)
            sorted_df['CLOSE'] = np.where(sorted_df['TIME_FRAME'] == "EOD", sorted_df['CLOSE_SH_1'], sorted_df['CLOSE'])
            sorted_df.drop(columns=['CLOSE_SH_1'],inplace=True)
            sorted_df["CUMMULATIVE_VOLUME"] = sorted_df["CUMMULATIVE_VOLUME"].fillna(method='ffill')
            return sorted_df

        def fill_indices_missing_candles(formatted_stock_min):
            output = []
            start_time = datetime(1900, 1, 1, 9, 15, 59)  # Change this to your desired start time
            timelist = [(start_time + timedelta(minutes=i-1)) for i in range(1, 376)]
            time_df = pd.DataFrame({'TIME' : timelist})
            formatted_stock_min['TIME'] = pd.to_datetime(formatted_stock_min['TIME'], format="%H:%M:%S")
            grouped = formatted_stock_min.groupby(['DATE', 'SYMBOL']).agg(COUNT=('TIME', 'count')).reset_index()
            for index,row in grouped.iterrows():
                if row.COUNT == 375:
                    inner_df = formatted_stock_min[(formatted_stock_min['DATE'] == row.DATE) & (formatted_stock_min['SYMBOL'] == row.SYMBOL)].reset_index(drop=True)
                    output.append(inner_df.copy())
                else:
                    inner_df = formatted_stock_min[(formatted_stock_min['DATE'] == row.DATE) & (formatted_stock_min['SYMBOL'] == row.SYMBOL)].reset_index(drop=True)
                    merged = pd.merge(inner_df, time_df, how="outer", on="TIME", indicator=True)
                    merged['DATE'] = inner_df.iloc[0]['DATE']
                    merged['DAY'] = inner_df.iloc[0]['DAY']
                    merged['TIME_FRAME'] = inner_df.iloc[0]['TIME_FRAME']
                    merged['CATEGORY'] = inner_df.iloc[0]['CATEGORY']
                    merged['SYMBOL'] = inner_df.iloc[0]['SYMBOL']
                    merged['CANDLE_COUNT'] = merged.index + 1
                    merged['VOLUME'] = "XXXX"
                    try:
                        merged.drop(columns=['_merge', 'TOTAL_VOLUME'],inplace=True)
                    except:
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
            output_df = pd.concat(output, ignore_index=True)
            output_df['TIME'] = output_df['TIME'].dt.strftime("%H:%M:%S")
            output_df['CUMMULATIVE_VOLUME'] = "XXXX"
            return output_df
        
        def fill_stocks_missing_candles(formatted_stock_min):
            output = []
            start_time = datetime(1900, 1, 1, 9, 15, 59)  # Change this to your desired start time
            timelist = [(start_time + timedelta(minutes=i-1)) for i in range(1, 376)]
            time_df = pd.DataFrame({'TIME' : timelist})
            formatted_stock_min['TIME'] = pd.to_datetime(formatted_stock_min['TIME'], format="%H:%M:%S")
            grouped = formatted_stock_min.groupby(['DATE', 'SYMBOL']).agg(COUNT=('TIME', 'count')).reset_index()
            for index,row in grouped.iterrows():
                if row.COUNT == 375:
                    inner_df = formatted_stock_min[(formatted_stock_min['DATE'] == row.DATE) & (formatted_stock_min['SYMBOL'] == row.SYMBOL)].reset_index(drop=True)
                    inner_df['CUMMULATIVE_VOLUME'] = inner_df['VOLUME'].cumsum()
                    output.append(inner_df.copy())
                else:
                    inner_df = formatted_stock_min[(formatted_stock_min['DATE'] == row.DATE) & (formatted_stock_min['SYMBOL'] == row.SYMBOL)].reset_index(drop=True)
                    merged = pd.merge(inner_df, time_df, how="outer", on="TIME", indicator=True)
                    merged['DATE'] = inner_df.iloc[0]['DATE']
                    merged['DAY'] = inner_df.iloc[0]['DAY']
                    merged['TIME_FRAME'] = inner_df.iloc[0]['TIME_FRAME']
                    merged['CATEGORY'] = inner_df.iloc[0]['CATEGORY']
                    merged['SYMBOL'] = inner_df.iloc[0]['SYMBOL']
                    merged['CANDLE_COUNT'] = merged.index + 1
                    merged['VOLUME'] = merged['VOLUME'].fillna(0)
                    try:
                        merged.drop(columns=['_merge', 'TOTAL_VOLUME'],inplace=True)
                    except:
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

                    merged['CUMMULATIVE_VOLUME'] = merged['VOLUME'].cumsum()

                    output.append(merged.copy())
            output_df = pd.concat(output, ignore_index=True)
            output_df['TIME'] = output_df['TIME'].dt.strftime("%H:%M:%S")
            return output_df
        
        all_dates = set()

        for file in os.listdir(raw):
            all_dates.add(f"{file[-12:-4]}")

        for file in list(all_dates):
            if not file.endswith(valid_files):
                continue
            active_file_date = file
            print(file)
            stock_min = f"GFDLCM_STOCK_{file}.CSV"
            stock_eod = f"GFDLCM_STOCK_EOD_{file}.CSV"
            indices_min = f"GFDLCM_INDICES_{file}.CSV"
            indices_eod = f"GFDLCM_INDICES_EOD_{file}.CSV"

            stock_min_df = pd.read_csv(os.path.join(raw, stock_min))
            stock_eod_df = pd.read_csv(os.path.join(raw, stock_eod))
            indices_min_df = pd.read_csv(os.path.join(raw, indices_min))
            indices_eod_df = pd.read_csv(os.path.join(raw, indices_eod))

            formatted_stock_min = format_stock_min(stock_min_df)
            formatted_stock_min = fill_stocks_missing_candles(formatted_stock_min.copy())
            formatted_stock_eod = format_stock_eod(stock_eod_df)

            formatted_rbt_stocks,check_stock = rbt_stocks(formatted_stock_min, formatted_stock_eod)
            if check_stock == "T":
                final_merged_stocks = merge_stocks(formatted_stock_min, formatted_stock_eod)
                final_merged_stocks.to_csv(os.path.join(merged_stocks_path,f"NSE_CM_STOCKS_1M_{datetime.strptime(file, "%d%m%Y").strftime("%Y%m%d")}.csv"),index=False)

            formatted_indices_min = format_indices_min(indices_min_df)
            formatted_indices_min = fill_indices_missing_candles(formatted_indices_min.copy())
            formatted_indices_eod = format_indices_eod(indices_eod_df)
            formatted_rbt_indices,check_indices = rbt_indices(formatted_indices_min, formatted_indices_eod)
            if check_indices == "T":
                final_merged_indices = merge_indices(formatted_indices_min, formatted_indices_eod)
                final_merged_indices.to_csv(os.path.join(merged_indices_path,f"NSE_CM_INDICES_1M_{datetime.strptime(file, "%d%m%Y").strftime("%Y%m%d")}.csv"),index=False)

            formatted_stock_min.to_csv(os.path.join(formatted_stocks_min_path, f"NSE_CM_STOCKS_1_MIN_{file}.csv"), index=False)
            formatted_stock_eod.to_csv(os.path.join(formatted_stocks_eod_path, f"NSE_CM_STOCKS_EOD_{file}.csv"), index=False)
            formatted_indices_min.to_csv(os.path.join(formatted_indices_min_path, f"NSE_CM_INDICES_1_MIN_{file}.csv"), index=False)
            formatted_indices_eod.to_csv(os.path.join(formatted_indices_eod_path, f"NSE_CM_INDICES_EOD_{file}.csv"), index=False)
            formatted_rbt_stocks.to_csv(os.path.join(formatted_rbt_stocks_path, f"NSE_RBT_STOCKS_{file}_{check_stock}.csv"), index=False)
            formatted_rbt_indices.to_csv(os.path.join(formatted_rbt_indices_path, f"NSE_RBT_INDICES_{file}_{check_indices}.csv"), index=False)

        messagebox.showinfo("Success", "Formatting completed successfully!")
                
    except Exception as e:
        messagebox.showerror("Error", f"File {active_file_date} An error occurred: {str(e)}")

# Create main window
root = tk.Tk()
root.title("CASH MARKET FORMATTER")

# Set the minimum window size and disable resizing
root.minsize(600, 300)
root.resizable(False, False)

# Define the folder path variable
raw_path = tk.StringVar()

# Create and place widgets with padding
label = tk.Label(root, text="Select Raw Data Folder:")
label.pack(pady=(20, 10))  # Top padding: 20, Bottom padding: 10

frame = tk.Frame(root)
frame.pack(pady=(0, 20))  # Bottom padding: 20

# Entry box
entry = tk.Entry(frame, textvariable=raw_path, width=40)
entry.pack(side="left", padx=(0, 10))  # Right padding for spacing between entry and button

# Browse button
browse_button = tk.Button(frame, text="Browse", command=browse_folder)
browse_button.pack(side="left")

# Frame for Year and Month dropdowns
dropdown_frame = tk.Frame(root)
dropdown_frame.pack(pady=(10, 5))  # Top padding: 10, Bottom padding: 5

# Year dropdown
year_label = tk.Label(dropdown_frame, text="Select Year:")
year_label.pack(side="left", padx=(0, 10))  # Right padding for spacing between label and combobox

year_combobox = ttk.Combobox(dropdown_frame, values=[str(year) for year in range(2024, 2031)], width=10)
year_combobox.set("2025")  # Default selection
year_combobox.pack(side="left", padx=(0, 20))  # Right padding between the comboboxes

# Month dropdown
month_label = tk.Label(dropdown_frame, text="Select Month:")
month_label.pack(side="left", padx=(0, 10))  # Right padding for spacing between label and combobox

month_combobox = ttk.Combobox(dropdown_frame, values=[f"{month:02d}" for month in range(1, 13)], width=10)
month_combobox.set("01")  # Default selection
month_combobox.pack(side="left")

# Format button with margin top
format_button = tk.Button(root, text="Start Formatting", command=format_data)
format_button.pack(pady=(20, 10))  # Top padding: 20, Bottom padding: 10 (adds margin on top of the button)

# Add instructions below the buttons
info_label = tk.Label(root, text="Please avoid dragging the app while it is in the process of formatting.", font=("Arial", 10, "italic"))
info_label.pack(pady=(10, 20))  # Top padding: 10, Bottom padding: 20

# Run the GUI
root.mainloop()