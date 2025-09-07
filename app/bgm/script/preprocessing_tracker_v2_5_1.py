# !/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
# Preprocessing PPG Signal using Chebyshev II Order 4 

Input: In ear device rawdata (csv)
Output: pandas dataframe, col1: filtered PPG; 
                          col2: outlier indicator (0: no, 1: yes)


*Version*  
2.1 :  18/02/2022 : Initiation
2.3 :  24/02/2022 : Computation Speed optimisation : original ~ 4 seconds, now 0.5 seconds
2.3.1 :  1/03/2022 : New data format doesn't have header and []
2.3.2 :  23/03/2022 : Drop the row with NaN values
2.4 :  11/05/2022 : a) Adjust code for the deployment input format, b)normalise input after filtering
2.5 :  4/11/2022 : Simplify the preprocessing by using bandpass filter 
2.5.1 : 25/01/2023 : Change PPG input format to pd dataframe
"""

import time
import numpy as np
import pandas as pd
import warnings

warnings.simplefilter(action="ignore", category=FutureWarning)
import scipy
from scipy.signal import cheby2
from statsmodels.tsa.seasonal import seasonal_decompose
from numba import jit
from sklearn.preprocessing import MinMaxScaler


# Helper Functions
def Chebyshev2_bandpass_filter(data, low_cut, high_cut, fs, order=4):
    b, a = cheby2(
        order, 40, [low_cut / (fs / 2), high_cut / (fs / 2)], btype="bandpass"
    )
    y = scipy.signal.filtfilt(b, a, data)
    return y


def detect_outlier(data, threshold=3):
    """
    Z score outlier detection. Z-scores can quantify the unusualness of an
    observation when your data follow the normal distribution. Z-scores are
    the number of standard deviations above and below the mean that
    each value falls.

    Parameters
    ----------
    data : A signal

    PPI_values : Z score detection threshold. Defulat is +- 3 std.

    Return Features
    ---------
    outliers : a list of outlier indics
    ---------
    """

    # outliers=[]
    data = pd.DataFrame(data)
    data = data.reset_index(drop=True)
    # if threshold == None :
    #     threshold= 3  # +/- 3 std
    mean_1 = np.mean(data)
    std_1 = np.std(data)

    z_score = (data - mean_1) / std_1
    return list(np.where(np.abs(z_score) > threshold)[0])


# Main Function
def preprocessing(data):
    # Define constants
    lowcut = 0.3  # lower cutoff frequencies HR > 26
    highcut = 4  # upper cutoff frequencies, HR < 220
    freq = 50
    random_outlier_threshold = 1000  # If random

    # -----------------Data Conversion---------------------#
    # Digital-to-analog conversion (DAC)
    data["PPG"] = data.PPG * 5 / (2**16)

    # -------------Signal outlier issue fix----------------#
    ## This helps to identify outliers but not a good method to fix outliers
    data["indicator"] = data.PPG.diff()
    indicator_indx = data.index[abs(data.indicator) > 0.5].tolist()

    # if len(indicator_indx) > random_outlier_threshold:
    for i in indicator_indx:
        adj_val = data.iloc[i - 1].PPG - data.iloc[i].PPG
        data.loc[list(range(i, len(data))), "PPG"] += adj_val

    filtered_signal = Chebyshev2_bandpass_filter(data["PPG"], lowcut, highcut, freq)

    ## Standardise the range of input
    scaler = MinMaxScaler()
    filtered_signal = scaler.fit_transform(filtered_signal.reshape(-1, 1))
    filtered_signal = [item for sublist in filtered_signal for item in sublist]

    final_df = pd.DataFrame({"PPG_Filtered": filtered_signal})

    return final_df
