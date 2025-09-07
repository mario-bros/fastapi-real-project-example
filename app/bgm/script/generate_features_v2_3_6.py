#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
# Detecting Blood Glucose Level Anomaly using Wearable PPG Sensors 
    - PPG Feature Extraction
    
Created on Tue Feb 16 17:50:47 2021

@author: Bohan

# 30/4/2021 v1.1
1. Added new error msg 
2. Improve MSE functions with vectorization 

# 17/12/2021 v2.2
Changed waveform feature for new data preprocessing method (0 -> mean of data)

# 25/02/2022 v2.3
Optimised outlier detection code. Reduce computation from ~5 seconds to 2.3 seconds

# 1/03/2022 v2.3.1
Median and MAD calucation using Pandas has wrong values. Fix it with numpy

# 19/04/2022 v2.3.3
Update several constants

# 30/08/2022 v2.3.4
Update CWT features based on the latest analysis, change CWT_std to CWT_median

# 30/08/2022 v2.3.5
Setting Age limit - 18 to 100

# 25/01/2023 v2.3.6 
1. update BMI calculation as hieght is measured in CM
2. Change gender to F/M
"""

import numpy as np
from numpy.linalg import eig
import warnings

warnings.filterwarnings("ignore")
import pandas as pd

import scipy
from scipy import stats, signal
from scipy.linalg import toeplitz
from scipy.signal import find_peaks, argrelmax, argrelmin, welch

from statsmodels.tsa.stattools import acf
import spectrum
from numba import jit
import nolds

# ---------------------  Define constant  -------------------------------------#
#### Define PPG Complexity Analysis Constant
### Should change to global variales
freq = 50
m = 2  # subseries length
r = 0.1  # similarity tolerance
N = 12000  # data length, 4 mins
bmi_min = 12
hr_min = 30
min_num_PPI = 240
age_limit = [18, 100]


# -----------------------  Define helper functions  ---------------------------#
def create_col_names(prefix, postfix):
    """
    ## Create Column names for each statstical feature

    Parameters
    ----------

    prefix : string, a variable prefix, e.g cA, CD
    postfix : string, a variable postfix, e.g Acc_x, Acc_y, Acc_z
    cD : Coefficeints

    Return Features
    ---------
    A list of variable name
    ---------
    """
    col_names = []

    stats_prefix = ["mean", "std", "median", "skew", "kurt", "min", "max", "iqr", "MAD"]

    if prefix != "":
        col_names = [prefix + "_" + sub for sub in stats_prefix]

    if postfix != "":
        col_names = [sub + "_" + postfix for sub in col_names] + "_" + postfix

    return col_names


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

    outliers = []
    data = pd.DataFrame(data)
    data = data.reset_index(drop=True)
    # if threshold == None :
    #     threshold= 3  # +/- 3 std
    mean_1 = np.mean(data)
    std_1 = np.std(data)

    z_score = (data - mean_1) / std_1
    return list(np.where(np.abs(z_score) > threshold)[0])


def detect_peaks_n_troughs(signal, distance=10):
    """
    Determine the peaks and troughs in a give signal

    Parameters
    ----------
    signal : A given signal

    distance : The MINIMUM distance between consuecssive peaks or troughs

    Return Features
    ---------
    peaks, troughs : The lists of peaks and troughs indics
    ------
    """

    peaks, _ = find_peaks(signal.values, distance=10)
    troughs, _ = find_peaks(-signal.values, distance=10)

    return peaks, troughs


def calculate_stats_features(seq):
    """
    Caluclate statistical parameters of given sequence

    Parameters
    ----------

    seq : panda dataframe

    Return
    ---------
    Statistical Features

    """

    features = pd.DataFrame(index=[0])

    features["mean"] = np.mean(seq)
    features["std"] = np.std(seq)
    features["median"] = np.median(seq)
    features["skew"] = seq.skew()
    features["kurt"] = seq.kurt()
    features["min"] = seq.min()
    features["max"] = seq.max()
    features["iqr"] = np.subtract(*np.percentile(seq, [75, 25]))
    features["MAD"] = np.median(np.absolute(seq - np.median(seq)))

    return features


def Diff(li1, li2):
    return list(list(set(li1) - set(li2)) + list(set(li2) - set(li1)))


# ------------- Define features generating functions --------------------------#
## PPI calculation


def calculate_PPI(peaks, step):
    """
    Calculate Peak to peak interval and remove outliers

    Parameters
    ----------
    peaks : Detected peaks from the PPG signal

    step : The time interval

    Return Features
    ---------
    PPI : Cleaned PPI
    ------
    """

    PPI = pd.DataFrame(np.diff(peaks) * step)

    PPI_outlier_indx = detect_outlier(PPI, 2)

    ## Unit conversion, from second to millisecond
    PPI = pd.DataFrame(data=PPI.values * 1000)

    PPI = PPI.drop(PPI_outlier_indx)

    return PPI


## HRV Time Domain Analysis - Statistical (24)


def calculate_T_features(PPI_values):
    """
    Creates time domain Statistical HRV features from Peak-to-Peak intervals
    of a PPG signal.

    PPI_diff: HRV in ms

    Parameters
    ----------

    PPI_values : panda dataframe
        PPG Peak-to-Peak intervals in [ms]

    Return Features
    ---------
    features_ts : a Pandas dataframe that consists of all time domain
    HRV features
    ---------
    """
    PPI_diff = pd.DataFrame(data=np.abs(np.diff(PPI_values, axis=0)))
    PPI_sqdiff = np.power(PPI_diff, 2)
    nn20 = PPI_diff.iloc[np.where(PPI_diff > 20.0)[0]]
    nn50 = PPI_diff.iloc[np.where(PPI_diff > 50.0)[0]]

    column_name = [
        "BPM",
        "PPI_mean",
        "SDNN",
        "PPI_median",
        "PPI_skew",
        "PPI_kurt",
        "PPI_min",
        "PPI_max",
        "PPI_iqr",
        "PPI_MAD",
        "PPI_mnmd",
        "PPI_diff_mean",
        "SDSD",
        "PPI_diff_median",
        "PPI_diff_skew",
        "PPI_diff_kurt",
        "PPI_diff_min",
        "PPI_diff_max",
        "PPI_diff_iqr",
        "PPI_diff_MAD",
        "PPI_diff_mnmd",
        "RMSSD",
        "pnn20",
        "pnn50",
    ]

    features_ts = pd.DataFrame(np.nan, index=[0], columns=column_name)

    features_ts["BPM"] = 60000 / np.mean(PPI_values)

    # ------- Basic statistical parameters of a Peak to peak intervals series -

    features_ts.loc[:, "PPI_mean":"PPI_MAD"] = calculate_stats_features(
        PPI_values
    ).values

    features_ts["PPI_mnmd"] = features_ts["PPI_mean"] - features_ts["PPI_median"]
    # ------ Basic statistical parameters of an PPI/NNI differences series ----

    features_ts.loc[:, "PPI_diff_mean":"PPI_diff_MAD"] = calculate_stats_features(
        PPI_diff
    ).values

    features_ts["PPI_diff_mnmd"] = (
        features_ts["PPI_diff_mean"] - features_ts["PPI_diff_median"]
    )

    # ------------- Others  --------------------
    features_ts["RMSSD"] = np.sqrt(np.mean(PPI_sqdiff))

    features_ts["pnn20"] = float(len(nn20)) / float(len(PPI_diff))
    features_ts["pnn50"] = float(len(nn50)) / float(len(PPI_diff))

    return features_ts


## HRV Nonlinear Analysis - Poincaré plot (4)
def calcualte_Poincare(PPI_values):
    """
    Creates Poincaré plot from a series of PPG Peak-to-Peak intervals and
    derives the Poincaré related
    parameters SD1, SD2, SD1/SD2 ratio, and area of the Poincaré ellipse.

    References: [Tayel2015][Brennan2001][Github-pyHRV - Nonlinear Parameters]

    Parameters
    ----------
    ppi : panda dataframe
        PPG Peak-to-Peak intervals in [ms] or [s]
    show : bool, optional.
        If true, shows Poincaré plot (default: True)

    Return Features
    ---------
    poincare_plot : matplotlib figure object
        Poincaré plot figure

    features_Poincare : a Pandas dataframe that consists of all the
    following non-linear features

    sd1 : float
        Standard deviation (SD1) of the major axis
    sd2 : float, key: 'sd2'
        Standard deviation (SD2) of the minor axis
    sd_ratio: float
        Ratio between SD2 and SD1 (SD2/SD1)
    ellipse_area : float
        Area of the fitted ellipse
    ---------
    """
    column_name = ["sd1", "sd2", "sd1_sd2_ratio", "sd_area"]

    features_Poincare = pd.DataFrame(np.nan, index=[0], columns=column_name)

    x1 = np.array(PPI_values[:-1])
    x2 = np.array(PPI_values[1:])

    # Panda cannot assign float64 properly. so initiate with a ramndom
    # value and the problem solves.features_Poincare['sd1'] = x1[1]

    # SD1 & SD2 Computation
    sd1 = np.std(np.subtract(x1, x2) / np.sqrt(2))
    sd2 = np.std(np.add(x1, x2) / np.sqrt(2))

    features_Poincare["sd1"] = sd1
    features_Poincare["sd2"] = sd2

    features_Poincare["sd1_sd2_ratio"] = sd1 / sd2

    # Area of ellipse
    features_Poincare["sd_area"] = np.pi * sd1 * sd2

    return features_Poincare


## HRV Nonlinear Analysis - Sample Entropy (1)
def calcualte_sampen(PPI_values, emb_dim=2, tolerance=None):
    """
    Creates sample entropy from a series of PPG Peak-to-Peak intervals.

    Parameters
    ----------
    ppi : panda dataframe
        PPG Peak-to-Peak intervals in [ms] or [s]

    emb_dim (int):
        the embedding dimension (length of vectors to compare)

    tolerance : int, float, optional
        Tolerance distance for which the vectors to be considered equal
        (default: std(NNI) * 0.2).

    Return Features
    ----------
    feature_entropy : panda dataframe
        Sample entropy of the NNI series.
    """
    features_entropy = pd.DataFrame(index=[0])

    if tolerance == None:
        tolerance = 0.2 * (PPI_values.std()[0])
    else:
        try:
            tolerance = float(tolerance)
        except:
            raise TypeError(
                "Tolerance level cannot be converted to float."
                "Please verify that tolerance is a numeric (int or float)."
            )

    # Compute Sample Entropy
    sampen = float(nolds.sampen(PPI_values.values, emb_dim, tolerance))

    features_entropy["sample_entropy"] = sampen

    return features_entropy


## HRV Nonlinear - Detrended Fluctuation Analysis (2)
def calcualte_DFA(PPI_values):
    """
    Conducts Detrended Fluctuation Analysis for short and long-term
    fluctuation of a PPI series.
    In this study, both the short-term (DFAα1, 4 to 11 beats) and
    long-term (DFAα2, >11 beats) scaling exponents were calculated.

    References: [Joshua2008][Kuusela2014]
    [https://doi.org/10.1371/journal.pone.0147282]
    [PMID: 20809679][https://www.mdpi.com/2076-3417/10/3/1051]

    Parameters
    ----------
    ppi : panda dataframe
        PPG Peak-to-Peak intervals in [ms] or [s]

    optional : (Not implemented currently)
    short : array, 2 elements
        Interval limits of the short term fluctuations
        (default: None: [4, 11]).
    long : array, 2 elements
        Interval limits of the long term fluctuations
        (default: None: [11, 64]).

    Return Features
    ------------------------------------------
    features_DFA : panda dataframe
        DFA alpha values of the NNI series.

    [key : format]
    Description.
    dfa_short : float
        Alpha value of the short term fluctuations
    dfa_long : float
        Alpha value of the long term fluctuations

    """
    column_name_DFA = ["alpha1", "alpha2"]

    features_DFA = pd.DataFrame(np.nan, index=[0], columns=column_name_DFA)

    # Define intervals
    short = [4, 11]
    long = [11, 64]

    # Create arrays
    short = range(short[0], short[1] + 1)
    long = range(long[0], long[1] + 1)

    alpha1, dfa_short = nolds.dfa(PPI_values, short, debug_data=True, overlap=False)
    alpha2, dfa_long = nolds.dfa(PPI_values, long, debug_data=True, overlap=False)

    features_DFA["alpha1"] = alpha1
    features_DFA["alpha2"] = alpha2

    return features_DFA


## HRV Frequency Analysis - Welch Periodogram (16)
def _get_frequency_indices_array(freq, freq_bands):
    """Returns list of lists where each list contains all indices of
    the PSD frequencies within a frequency band.

    Parameters
    ----------
    freq : array
        Frequencies of the PSD.

    freq_bands : dict, optional
        Dictionary with frequency bands (tuples or list).
        Value format: (lower_freq_band_boundary, upper_freq_band_boundary)
                'vlf' Very low frequency  (default: (0.003Hz, 0.04Hz))
                'lf'  Low frequency       (default: (0.04Hz - 0.15Hz))
                'hf'  High frequency      (default: (0.15Hz - 0.4Hz))
    Returns
    -------
    vlf_i : array
        Indices of all frequencies within the ULF band.
    lf_i : array
        Indices of all frequencies within the ULF band.
    hf_i : array
        Indices of all frequencies within the ULF band.

    vlf_f : array
        Frequencies of the VLF band.
    lf_f : array
        Frequencies of the LF band.
    hf_f : array
        Frequencies of the HF band.
    """

    indices = []
    for key in freq_bands.keys():
        if freq_bands[key] is None:
            indices.append(None)
        else:
            indices.append(
                np.where((freq_bands[key][0] <= freq) & (freq <= freq_bands[key][1]))
            )

    vlf_i = indices[0][0]
    lf_i = indices[1][0]
    hf_i = indices[2][0]

    vlf_f = np.asarray(freq[vlf_i])
    lf_f = np.asarray(freq[lf_i])
    hf_f = np.asarray(freq[hf_i])
    return vlf_i, lf_i, hf_i, vlf_f, lf_f, hf_f


def calculate_welch_freq(PPI_Values, resample_freq=4, nfft=2**9, window="hamming"):
    """
    Computes a Power Spectral Density (PSD) estimation from the NNI series
    using the Welch’s method and computes all frequency domain parameters from
    this PSD according to the specified frequency bands.

    Requirement :
    HF is usually computed over a minimum of 1 minute of good signal.
    LF is usually computed over a minimum of 2 minutes of good signal.

    Frequency band : dict, optional
    Dictionary with frequency bands (2-element tuples or list)
            Value format: (lower_freq_band_boundary, upper_freq_band_boundary)
            Keys:
            'vlf'  Very low frequency  (default: (0.000Hz, 0.04Hz))
            'lf'   Low frequency       (default: (0.04Hz - 0.15Hz))
            'hf'   High frequency      (default: (0.15Hz - 0.4Hz))

    Notes
    ----------
    Resampling and interpolate : Because RRI/PPI are unevenly spaced and
    we must interpolate it for accurate PSD estimation.

    Parameters
    ----------

    PPI_Values : panda dataframe
        PPG Peak-to-Peak intervals in [ms] or [s]

    resample_freq: int
        Rasmpling frequency for interpolation method(default: 4Hz)

    nfft : int
        Number of points computed for the FFT result (default: 2^9 =512)

    window : scipy window function, optional
        Window function used for PSD estimation (default: 'hamming')

    Return
    ---------
    Welch Periodogram Features

    Peak frequencies of all frequency bands in [Hz] (key: 'Welch_peak')
    Absolute powers of all frequency bands in [ms^2] (key: 'Welch_abs')
    Relative powers of all frequency bands in [%] (key: 'Welch_rel')
    Logarithmic powers of all frequency bands [-] (key: 'Welch_log')
    Normalized powers of all frequency bands [-](key: 'Welch_norms')
    LF/HF ratio [–] (key: 'Welch_ratio')
    Total power over all frequency bands in [ms^] (key: 'Welch_total')

    """

    PPI_Values = PPI_Values.squeeze()

    column_name_Welch = [
        "Welch_vlf_power",
        "Welch_lf_power",
        "Welch_hf_power",
        "Welch_total_power",
        "Welch_vlf_peak",
        "Welch_lf_peak",
        "Welch_hf_peak",
        "Welch_vlf_rel",
        "Welch_lf_rel",
        "Welch_hf_rel",
        "Welch_vlf_log",
        "Welch_lf_log",
        "Welch_hf_log",
        "Welch_ratio",
        "Welch_lf_norm",
        "Welch_hf_norm",
    ]

    features_welch_freq = pd.DataFrame(np.nan, index=[0], columns=column_name_Welch)

    freq_bands = {"vlf": [0, 0.04], "lf": [0.04, 0.15], "hf": [0.15, 0.4]}

    # Interpolate singal, choose Cubic spline interpolation as
    # the polynominal nature of the signal
    fs = resample_freq
    t = np.cumsum(PPI_Values).squeeze()
    t -= t.iloc[0]

    f_interpol = scipy.interpolate.interp1d(t.values, PPI_Values.values, "cubic")
    t_interpol = np.arange(t.iloc[0], t.iloc[-1], 1000.0 / fs)
    nn_interpol = f_interpol(t_interpol)

    # Adapt 'nperseg' according to the total duration of
    # the NNI series (5min threshold = 300000ms)
    ## nperseg = Length of each segment. Defaults to 256.
    if t.max() < 300000:
        nperseg = nfft
    else:
        nperseg = 256

    # Compute power spectral density estimation (where the magic happens)
    frequencies, powers = welch(
        x=nn_interpol,
        fs=fs,
        window=window,
        nperseg=nperseg,
        nfft=nfft,
        scaling="density",
    )

    df = frequencies[1] - frequencies[0]

    vlf_i, lf_i, hf_i, vlf_f, lf_f, hf_f = _get_frequency_indices_array(
        frequencies, freq_bands
    )

    # Absolute powers
    vlf_power = np.sum(powers[vlf_i]) * df
    lf_power = np.sum(powers[lf_i]) * df
    hf_power = np.sum(powers[hf_i]) * df
    abs_powers = (vlf_power, lf_power, hf_power)

    total_power = np.sum(abs_powers)

    features_welch_freq["Welch_vlf_power"] = vlf_power
    features_welch_freq["Welch_lf_power"] = lf_power
    features_welch_freq["Welch_hf_power"] = hf_power
    features_welch_freq["Welch_total_power"] = total_power

    features_welch_freq["Welch_vlf_peak"] = vlf_f[np.argmax(powers[vlf_i])]
    features_welch_freq["Welch_lf_peak"] = lf_f[np.argmax(powers[lf_i])]
    features_welch_freq["Welch_hf_peak"] = hf_f[np.argmax(powers[hf_i])]

    # Relative powers
    rels = tuple([float(x) / total_power * 100 for x in abs_powers])
    features_welch_freq["Welch_vlf_rel"] = rels[0]
    features_welch_freq["Welch_lf_rel"] = rels[1]
    features_welch_freq["Welch_hf_rel"] = rels[2]

    # logarithmic powers
    logs = tuple([float(np.log(x)) for x in abs_powers])
    features_welch_freq["Welch_vlf_log"] = logs[0]
    features_welch_freq["Welch_lf_log"] = logs[1]
    features_welch_freq["Welch_hf_log"] = logs[2]

    # LF/HF ratio
    features_welch_freq["Welch_ratio"] = float(lf_power) / hf_power

    # Normalized powers
    norms = tuple([100 * x / (lf_power + hf_power) for x in [lf_power, hf_power]])
    features_welch_freq["Welch_lf_norm"] = norms[0]
    features_welch_freq["Welch_hf_norm"] = norms[1]

    return features_welch_freq


## HRV Frequency Analysis - Autoregessive (16)
def calculate_AR_freq(PPI_Values, order=7, resample_freq=4, nfft=2**12):
    """
    Computes a Power Spectral Density (PSD) estimation from the NNI series
    using the Autogressive method and computes all frequency domain parameters
    from this PSD according to the specified frequency bands.

    Requirement :
    HF is usually computed over a minimum of 1 minute of good signal.
    LF is usually computed over a minimum of 2 minutes of good signal.

    Frequency band : dict, optional
    Dictionary with frequency bands (2-element tuples or list)
            Value format: (lower_freq_band_boundary, upper_freq_band_boundary)
            Keys:
            'vlf'  Very low frequency  (default: (0.000Hz, 0.04Hz))
            'lf'   Low frequency       (default: (0.04Hz - 0.15Hz))
            'hf'   High frequency      (default: (0.15Hz - 0.4Hz))

    Notes
    ----------
    Resampling and interpolate : Because RRI/PPI are unevenly spaced and
    we must interpolate it for accurate PSD estimation.

    Parameters
    ----------

    PPI_Values : panda dataframe
        PPG Peak-to-Peak intervals in [ms] or [s]

    order : int
        model order (default : 7)

    resample_freq: int
        Rasmpling frequency for interpolation method(default: 4Hz)

    nfft : int
        Number of points computed for the FFT result (default: 2^12 =4096)

    Return
    ---------
    Autoregressive Features

    Peak frequencies of all frequency bands in [Hz] (key: 'ar_peak')
    Absolute powers of all frequency bands in [ms^2][(key: 'ar_abs')
    Relative powers of all frequency bands [%] (key: 'ar_rel')
    Logarithmic powers of all frequency bands [-] (key: 'ar_log')
    Normalized powers of all frequency bands [-] (key: 'ar_norms')
    LF/HF ratio [-] (key: 'ar_ratio')
    Total power over all frequency bands in [ms^2] (key: 'ar_total')
    AR_coef :

    """
    PPI_Values = PPI_Values.squeeze()

    column_name_AR = [
        "AR_vlf_power",
        "AR_lf_power",
        "AR_hf_power",
        "AR_total_power",
        "AR_vlf_peak",
        "AR_lf_peak",
        "AR_hf_peak",
        "AR_vlf_rel",
        "AR_lf_rel",
        "AR_hf_rel",
        "AR_vlf_log",
        "AR_lf_log",
        "AR_hf_log",
        "AR_ratio",
        "AR_lf_norm",
        "AR_hf_norm",
        "AR_coef_1",
        "AR_coef_2",
        "AR_coef_3",
        "AR_coef_4",
        "AR_coef_5",
        "AR_coef_6",
        "AR_coef_7",
    ]

    features_AR_freq = pd.DataFrame(np.nan, index=[0], columns=column_name_AR)

    freq_bands = {"vlf": [0, 0.04], "lf": [0.04, 0.15], "hf": [0.15, 0.4]}

    # Interpolate singal, choose Cubic spline interpolation as the polynominal nature of the signal
    fs = resample_freq
    t = np.cumsum(PPI_Values).squeeze()
    t -= t.iloc[0]

    f_interpol = scipy.interpolate.interp1d(t.values, PPI_Values.values, "cubic")
    t_interpol = np.arange(t.iloc[0], t.iloc[-1], 1000.0 / fs)
    nn_interpol = f_interpol(t_interpol)

    # Compute autoregressive PSD
    ar = spectrum.pyule(
        data=nn_interpol, order=order, NFFT=nfft, sampling=fs, scale_by_freq=False
    )
    ar()

    # Compute autoregressive coefficients
    [ar_coef, var, reflec] = spectrum.aryule(nn_interpol, order=order)

    # Get frequencies and powers
    frequencies = np.asarray(ar.frequencies())
    psd = np.asarray(ar.psd)
    powers = np.asarray(
        10 * np.log10(psd) * 10**3
    )  # * 10**3 to compensate with ms^2 to s^2 conversion

    # Compute frequency resolution
    df = frequencies[1] - frequencies[0]

    vlf_i, lf_i, hf_i, vlf_f, lf_f, hf_f = _get_frequency_indices_array(
        frequencies, freq_bands
    )

    # Absolute powers
    vlf_power = np.sum(powers[vlf_i]) * df
    lf_power = np.sum(powers[lf_i]) * df
    hf_power = np.sum(powers[hf_i]) * df
    abs_powers = (vlf_power, lf_power, hf_power)

    total_power = np.sum(abs_powers)

    features_AR_freq["AR_vlf_power"] = vlf_power
    features_AR_freq["AR_lf_power"] = lf_power
    features_AR_freq["AR_hf_power"] = hf_power
    features_AR_freq["AR_total_power"] = total_power

    features_AR_freq["AR_vlf_peak"] = vlf_f[np.argmax(powers[vlf_i])]
    features_AR_freq["AR_lf_peak"] = lf_f[np.argmax(powers[lf_i])]
    features_AR_freq["AR_hf_peak"] = hf_f[np.argmax(powers[hf_i])]

    # Relative powers
    rels = tuple([float(x) / total_power * 100 for x in abs_powers])
    features_AR_freq["AR_vlf_rel"] = rels[0]
    features_AR_freq["AR_lf_rel"] = rels[1]
    features_AR_freq["AR_hf_rel"] = rels[2]

    # logarithmic powers
    logs = tuple([float(np.log(x)) for x in abs_powers])
    features_AR_freq["AR_vlf_log"] = logs[0]
    features_AR_freq["AR_lf_log"] = logs[1]
    features_AR_freq["AR_hf_log"] = logs[2]

    # LF/HF ratio
    features_AR_freq["AR_ratio"] = float(lf_power) / hf_power

    # Normalized powers
    norms = tuple([100 * x / (lf_power + hf_power) for x in [lf_power, hf_power]])
    features_AR_freq["AR_lf_norm"] = norms[0]
    features_AR_freq["AR_hf_norm"] = norms[1]

    features_AR_freq.loc[:, "AR_coef_1":"AR_coef_7"] = ar_coef

    return features_AR_freq


## Heart Rate feature with rolling window (9)
def calculate_hr_window_features(peaks_indx, step_ts, timeframe=30):
    """
    1. Creates a sliding window to calcualte the number of peaks within a timeframe and
    calculate Heartrate (bpm) within this timeframe
    2. Calculate the heartrate features base on the heartrate dataframe

    Parameters
    ----------

    peaks_indx : A list contains the indics of the peak locations

    timeframe :  A given timeframe to calculate the current Heartrate (default = 10 seconds)

    step_ts : The step duration based on the sampling frequency, eg 1/freq

    Return Features
    ---------
    HR_mnmd : Difference of the mean and median of heart rate count

    """
    ## Initiate the constant and starting index
    win_size = int(timeframe / step_ts)
    last_index = peaks_indx[-1]

    start_index = 0
    end_index = start_index + win_size
    hr_bpm = pd.DataFrame(columns=["HR"])

    ## Create empty HR features dataframe
    column_name_HR = create_col_names("HR", "")
    column_name_HR.append("HR_mnmd")
    features_HR_rolling_win = pd.DataFrame(np.nan, index=[0], columns=column_name_HR)

    while end_index < last_index:
        nun_peaks = len(
            peaks_indx[(peaks_indx > start_index) & (peaks_indx < end_index)]
        )
        hr_bpm = hr_bpm.append(
            pd.DataFrame([60 / timeframe * nun_peaks], columns=["HR"]),
            ignore_index=True,
        )
        start_index = end_index
        end_index = start_index + win_size

    # ------------ Basic statistical parameters of Heartrate series ---------------
    features_HR_rolling_win.loc[:, "HR_mean":"HR_MAD"] = calculate_stats_features(
        hr_bpm["HR"]
    ).values

    features_HR_rolling_win.loc[:, "HR_mnmd"] = (
        features_HR_rolling_win["HR_mean"] - features_HR_rolling_win["HR_median"]
    )

    return features_HR_rolling_win


##  PPG waveform Features (90)
def find_extrema(signal):
    signal = np.array(signal)
    extrema_index = np.sort(
        np.unique(np.concatenate((argrelmax(signal)[0], argrelmin(signal)[0])))
    )
    extrema = signal[extrema_index]
    return zip(extrema_index.tolist(), extrema.tolist())


def extract_ppg_single_waveform(signal, sample_rate):
    # threshold = (max(signal) - min(signal)) * 0.5
    single_waveforms = []
    last_extremum_index = None
    last_extremum = None
    last_single_waveform_start_index = None
    for extremum_index, extremum in find_extrema(signal):
        if last_extremum is not None:  # and extremum - last_extremum > threshold:
            if last_single_waveform_start_index is not None:
                single_waveform = signal[
                    last_single_waveform_start_index:last_extremum_index
                ]
                #             if validate_ppg_single_waveform(single_waveform, sample_rate):
                single_waveforms.append(single_waveform)
            last_single_waveform_start_index = last_extremum_index
        last_extremum_index = extremum_index
        last_extremum = extremum
    return single_waveforms


def validate_waveform_features(
    Systolic_peaks, Dicrotic_notch, A_RE, A_FE, slope_rise, slope_fall, PPG_SIGNALS
):
    """
    Validate and filter the waveform features obtained.
    Due to the outlier cases, some values are incorrect


    Parameters
    ----------

    Waveform Features signal : List

    RE      : Rising Edge
    FE      : Falling Edge
    t_RE    : Rising Edge time
    t_FE    : Falling Edge time
    diff_t : Time between systolic and diastolic peaks
    A_RE    : Area Under the Rising Edges half curve
    A_FE    : Area Under the Falling Edge half curve
    A_ratio : Ratio of A_RE over A_FE
    slope_rise : Rising Edge rising slope
    slope_fall : Diastolic peak falling slope

    Checking criteria :
    1. RE > 0 and FE < 0.
    2. 0 cases are known outliers. Remove them form RE and FE.
    ## Due to the conditioning in the previous for loop, there is no 0 cases in A_ratio and diff_t
    3. A_RE and A_FE might be 0 due to outliers in RE and FE
    4. slope_rise > 0 and slope_fall < 0

    Return
    ---------
    Filter and validated Waveform Features

    """
    mean_value = PPG_SIGNALS.mean()  # **#
    # 1 Check Systolic_peaks
    temp = np.where(np.array(Systolic_peaks) <= mean_value)[0]  # **#
    if temp.size != 0:
        Systolic_peaks = [i for j, i in enumerate(Systolic_peaks) if j not in temp]

    # 2 Check Dicrotic_notch
    temp = np.where(np.array(Dicrotic_notch) >= mean_value)[0]  # **#
    if temp.size != 0:
        Dicrotic_notch = [i for j, i in enumerate(Dicrotic_notch) if j not in temp]

    # 3 Check A_RE
    temp = np.where(np.array(A_RE) <= 0)[0]
    if temp.size != 0:
        A_RE = [i for j, i in enumerate(A_RE) if j not in temp]

    # 4 Check A_FE
    temp = np.where(np.array(A_FE) <= 0)[0]
    if temp.size != 0:
        A_FE = [i for j, i in enumerate(A_FE) if j not in temp]

    # Check slope_rise
    temp = np.where(np.array(slope_rise) <= 0)[0]
    if temp.size != 0:
        slope_rise = [i for j, i in enumerate(slope_rise) if j not in temp]

    # Check slope_fall
    temp = np.where(np.array(slope_fall) >= 0)[0]
    if temp.size != 0:
        slope_fall = [i for j, i in enumerate(slope_fall) if j not in temp]

    return Systolic_peaks, Dicrotic_notch, A_RE, A_FE, slope_rise, slope_fall


def extract_waveform_features(PPG_SIGNALS, sample_rate, outlier_indx):
    """
    Compute the waveform features. To have accurate result, the feature extraction won't
    be calculated around the outlier regions.


    Parameters
    ----------

    PPG signal : panda dataframe
        Flited PPG Signals

    sample_freq: int
        Smpling frequency of the signal (25 or 50 Hz)

    outlier_indx : outlier indics from outlier detection

    Return
    ---------
    Waveform Features

    RE      : Rising edge peaks
    FE      : Falling edge notch
    t_RE    : Rising Edge time
    t_SN    : Falling Edge time
    diff_t  : Time between systolic and diastolic peaks
    A_RE    : Area Under the Rising Edges half curve
    A_FE    : Area Under the Falling Edge half curve
    A_ratio : Ratio of A_RE over A_FE
    slope_rise : Rising Edge rising slope
    slope_fall : Diastolic peak falling slope

    """

    column_name_waveform = create_col_names("RE", "")
    column_name_waveform += create_col_names("FE", "")
    column_name_waveform += create_col_names("t_RE", "")
    column_name_waveform += create_col_names("t_FE", "")
    column_name_waveform += create_col_names("diff_t", "")
    column_name_waveform += create_col_names("A_RE", "")
    column_name_waveform += create_col_names("A_FE", "")
    column_name_waveform += create_col_names("A_ratio", "")
    column_name_waveform += create_col_names("A_Pulse", "")
    column_name_waveform += create_col_names("slope_r", "")
    column_name_waveform += create_col_names("slope_f", "")
    column_name_waveform += [
        "RE_mnmd",
        "FE_mnmd",
        "t_RE_mnmd",
        "t_FE_mnmd",
        "diff_t_mnmd",
        "A_RE_mnmd",
        "A_FE_mnmd",
        "A_ratio_mnmd",
        "A_Pulse_mnmd",
        "slope_r_mnmd",
        "slope_f_mnmd",
    ]

    features_wavef_f = pd.DataFrame(np.nan, index=[0], columns=column_name_waveform)

    mean_value = PPG_SIGNALS.mean()

    ## Force outlier to be zero -> mean
    PPG_SIGNALS[outlier_indx] = mean_value  # **# 0

    ## Delta t for current signal
    delta_t = 1 / sample_rate

    ## Extract single waveform for the entire signal.
    ## The signal waveform will be either Systolic or Dicrotic Period
    single_waveform = extract_ppg_single_waveform(PPG_SIGNALS, sample_rate)

    ## Temp varibles
    temp = pd.DataFrame(single_waveform).T
    # temp_values  = np.array([item for sublist in single_waveform for item in sublist])

    ## Find the indics of maxima and minima in each single waveform
    maxima_index = temp.idxmax().values
    minima_index = temp.idxmin().values

    ## Declare features
    Systolic_peaks = []
    Dicrotic_notch = []
    t_RE = []
    t_FE = []
    diff_t = []
    A_RE = []
    A_FE = []
    A_ratio = []
    slope_rise = []
    slope_fall = []
    A_Pulse = []

    for elem_max_indx, elem_min_indx in zip(maxima_index, minima_index):
        if elem_max_indx < elem_min_indx:  # Dicrotic Period
            Dicrotic_notch.append(PPG_SIGNALS[elem_min_indx])
            t_FE.append((elem_min_indx - elem_max_indx) * delta_t)
            A_FE.append(
                np.abs(np.trapz(PPG_SIGNALS[elem_max_indx:elem_min_indx], dx=delta_t))
            )
            slope_fall.append(
                (PPG_SIGNALS[elem_min_indx] - PPG_SIGNALS[elem_max_indx])
                / (elem_min_indx - elem_max_indx)
                * delta_t
            )
            ## Assume it is from the same cycle
            if (
                (t_RE != [])
                and (Dicrotic_notch[-1] < mean_value)
                and (Systolic_peaks[-1] > mean_value)
                and (A_RE[-1] != 0)
                and (A_FE[-1] != 0)
            ):  # **#
                A_ratio.append(A_RE[-1] / A_FE[-1])
                A_Pulse.append(A_RE[-1] + A_FE[-1])
            if (
                (t_RE != [])
                and (Dicrotic_notch[-1] < mean_value)
                and (Systolic_peaks[-1] > mean_value)
                and (t_RE[-1] != 0)
                and (t_FE[-1] != 0)
            ):
                diff_t.append(t_RE[-1] - t_FE[-1])
        elif elem_max_indx > elem_min_indx:  # Systolic Period
            Systolic_peaks.append(PPG_SIGNALS[elem_max_indx])
            t_RE.append((elem_max_indx - elem_min_indx) * delta_t)
            A_RE.append(
                np.abs(np.trapz(PPG_SIGNALS[elem_min_indx:elem_max_indx], dx=delta_t))
            )
            slope_rise.append(
                (PPG_SIGNALS[elem_max_indx] - PPG_SIGNALS[elem_min_indx])
                / (elem_max_indx - elem_min_indx)
                * delta_t
            )
        else:
            pass

    (
        Systolic_peaks_,
        Dicrotic_notch_,
        A_RE_,
        A_FE_,
        slope_rise_,
        slope_fall_,
    ) = validate_waveform_features(
        Systolic_peaks, Dicrotic_notch, A_RE, A_FE, slope_rise, slope_fall, PPG_SIGNALS
    )

    features_wavef_f.loc[:, "RE_mean":"RE_MAD"] = calculate_stats_features(
        pd.DataFrame(Systolic_peaks_)
    ).values
    features_wavef_f.loc[:, "FE_mean":"FE_MAD"] = calculate_stats_features(
        pd.DataFrame(Dicrotic_notch_)
    ).values

    features_wavef_f.loc[:, "t_RE_mean":"t_RE_MAD"] = calculate_stats_features(
        pd.DataFrame(t_RE)
    ).values
    features_wavef_f.loc[:, "t_FE_mean":"t_FE_MAD"] = calculate_stats_features(
        pd.DataFrame(t_FE)
    ).values

    features_wavef_f.loc[:, "diff_t_mean":"diff_t_MAD"] = calculate_stats_features(
        pd.DataFrame(diff_t)
    ).values

    features_wavef_f.loc[:, "A_RE_mean":"A_RE_MAD"] = calculate_stats_features(
        pd.DataFrame(A_RE_)
    ).values
    features_wavef_f.loc[:, "A_FE_mean":"A_FE_MAD"] = calculate_stats_features(
        pd.DataFrame(A_FE_)
    ).values
    features_wavef_f.loc[:, "A_ratio_mean":"A_ratio_MAD"] = calculate_stats_features(
        pd.DataFrame(A_ratio)
    ).values
    features_wavef_f.loc[:, "A_Pulse_mean":"A_Pulse_MAD"] = calculate_stats_features(
        pd.DataFrame(A_Pulse)
    ).values

    features_wavef_f.loc[:, "slope_r_mean":"slope_r_MAD"] = calculate_stats_features(
        pd.DataFrame(slope_rise_)
    ).values
    features_wavef_f.loc[:, "slope_f_mean":"slope_f_MAD"] = calculate_stats_features(
        pd.DataFrame(slope_fall_)
    ).values

    features_wavef_f.loc[:, "RE_mnmd":"slope_f_mnmd"] = [
        (features_wavef_f["RE_mean"] - features_wavef_f["RE_median"])[0],
        (features_wavef_f["FE_mean"] - features_wavef_f["FE_median"])[0],
        (features_wavef_f["t_RE_mean"] - features_wavef_f["t_RE_median"])[0],
        (features_wavef_f["t_FE_mean"] - features_wavef_f["t_FE_median"])[0],
        (features_wavef_f["diff_t_mean"] - features_wavef_f["diff_t_median"])[0],
        (features_wavef_f["A_RE_mean"] - features_wavef_f["A_RE_median"])[0],
        (features_wavef_f["A_FE_mean"] - features_wavef_f["A_FE_median"])[0],
        (features_wavef_f["A_ratio_mean"] - features_wavef_f["A_ratio_median"])[0],
        (features_wavef_f["A_Pulse_mean"] - features_wavef_f["A_Pulse_median"])[0],
        (features_wavef_f["slope_r_mean"] - features_wavef_f["slope_r_median"])[0],
        (features_wavef_f["slope_f_mean"] - features_wavef_f["slope_f_median"])[0],
    ]

    return features_wavef_f


def calculate_FPPG_Eigan_features(PPG_SIGNALS):
    """
    Compute an autocorrelation sequence of First derivative of PPG (FPPG)
    signal was determined up to 100 lags (equal to the interpolated
    bins used for pulse formation). Then we applied Eigen value decomposition
    on half sequence of the covariance matrix to obtain Eigen values.
    Two Eigen values with highest magnitude.

    Parameters
    ----------
    PPG signal : panda dataframe
        Flited PPG Signals

    outlier_indx : outlier indics from outlier detection

    Return
    ---------
    FPPG_Eigan_features

    """

    ## Obtain the first derivative of PPG
    derivative_1 = np.gradient(PPG_SIGNALS, 1)

    ## Compyte the covariance matrix
    autocor = acf(derivative_1, nlags=100)[2:52]
    autocorMatrix = toeplitz(autocor, np.hstack((autocor[0], np.conj(autocor[1:]))))

    ## Extract the first two eigan values
    eig_val, eig_vec = eig(autocorMatrix)
    FPPG_Eigan_features = pd.DataFrame(
        [eig_val.tolist()[0:2]], columns=["FPPG_Eigan1", "FPPG_Eigan2"]
    )

    return FPPG_Eigan_features


def calculate_CWT_features(PPG_SIGNALS, sample_rate=50, scales=32):
    """
    Compute the Continuous Wavelet Transform with Mexican Hat Wavelet. To have accurate result, the feature extraction won't
    be calculated around the outlier regions.


    Parameters
    ----------

    PPG signal : panda dataframe
        Flited PPG Signals

    sample_freq: int
        Smpling frequency of the signal (50 Hz)

    scales : int
        The wavelet scales to use. One can use
        f = scale2frequency(wavelet, scale)/sampling_period
        to determine what physical frequency, f.

    Return
    ---------
    CWT std and max (std *, std max **)

    """

    features_CWT = pd.DataFrame(
        np.nan, index=[0], columns=["CWT_mean", "CWT_median", "CWT_max"]
    )

    widths = np.arange(1, scales)
    cwtmatr = signal.cwt(PPG_SIGNALS, signal.ricker, widths)

    # ------------ Basic statistical parameters of CWT ---------------
    features_CWT.loc[:, "CWT_mean"] = np.mean(cwtmatr)
    features_CWT.loc[:, "CWT_median"] = np.median(cwtmatr)
    features_CWT.loc[:, "CWT_max"] = cwtmatr.max()

    return features_CWT


def calculate_KTE_features(PPG_SIGNALS):
    """
    Use matrix operation to calcualte Kaiser-Teager energy stastical features.

    Parameters
    ----------

    PPG signal : panda dataframe
        Flited PPG Signals

    Return Features
    ---------
    Statstical feature of KTE

    """

    column_name_KTE = create_col_names("KTE", "")
    column_name_KTE.append("KTE_mnmd")

    features_KTE = pd.DataFrame(np.nan, index=[0], columns=column_name_KTE)
    features_KTE_temp = pd.DataFrame(np.nan, index=[0], columns=column_name_KTE)

    ## Generating frames
    min_num_frame = 20
    win_size = 240
    overlap_percent = 0.5  # change
    frame_data = []

    nonoverlap = np.ceil(win_size * (1 - overlap_percent))
    nlen = len(PPG_SIGNALS)

    nFrame = min(min_num_frame, np.floor((nlen - win_size) / nonoverlap + 1))
    nFrame = int(nFrame)

    start_index = 0
    end_index = start_index + win_size

    def compute_KTE_remove_outliers(data):
        data_ = data.values
        data_len = len(data_)
        KTE = ((data_[1 : (data_len - 1)]) ** 2) - (
            data_[0 : (data_len - 2)] * data_[2:(data_len)]
        )
        KRE_outlier = detect_outlier(KTE, 2)
        KTE = np.delete(KTE, KRE_outlier)
        return KTE

    for i in range(nFrame):
        frame_data = PPG_SIGNALS.iloc[start_index:end_index]
        frame_data_KTE = compute_KTE_remove_outliers(frame_data)
        frame_data_KTE_stat = calculate_stats_features(
            pd.DataFrame(frame_data_KTE)
        ).values[0]
        mnmd_temp = frame_data_KTE_stat[0] - frame_data_KTE_stat[2]
        frame_data_KTE_stat = np.append(frame_data_KTE_stat, mnmd_temp)
        features_KTE_temp.loc[i, "KTE_mean":"KTE_mnmd"] = frame_data_KTE_stat
        start_index = end_index
        end_index = start_index + win_size

    features_KTE.loc[0, "KTE_mean":"KTE_mnmd"] = features_KTE_temp.mean(axis=0)

    return features_KTE


def calculate_LOG_features(PPG_SIGNALS):
    """
    Calculate Log Energy Profile of the PPG signal.

    Parameters
    ----------

    PPG signal : panda dataframe
        Flited PPG Signals

    Return Features
    ---------
    statistical feature of LOG engergy profile

    """
    temp_column_name = create_col_names("LOG", "")
    temp_column_name.append("LOG_mnmd")
    [temp_column_name.append("LOG_AR_coef_" + str(i)) for i in range(1, 8)]

    features_LOG = pd.DataFrame(np.nan, index=[0], columns=temp_column_name)

    small_const = np.exp(-22)
    # Small constant is needed in case of the zero values cause a negative infinite values
    ## Generating frames
    min_num_frame = 20
    win_size = 500
    overlap_percent = 0.5  # change
    frame_data = []
    frame_data_LOG = []

    nonoverlap = np.ceil(win_size * (1 - overlap_percent))
    nlen = len(PPG_SIGNALS)

    nFrame = min(min_num_frame, np.floor((nlen - win_size) / nonoverlap + 1))
    nFrame = int(nFrame)

    start_index = 0
    end_index = start_index + win_size

    def compute_LOG(data):
        data_ = data.values * 10
        LOG = np.log2(np.sum(data_**2) + small_const)
        return LOG

    for i in range(nFrame):
        frame_data = PPG_SIGNALS.iloc[start_index:end_index]
        LOG_value = compute_LOG(frame_data)
        if LOG_value > 0:
            frame_data_LOG = np.append(frame_data_LOG, LOG_value)
        start_index = end_index
        end_index = start_index + win_size

    LOG_outlier = detect_outlier(frame_data_LOG, 3)
    frame_data_LOG = np.delete(frame_data_LOG, LOG_outlier)

    # ------------ Basic statistical parameters ---------------------
    features_LOG.loc[:, "LOG_mean":"LOG_MAD"] = calculate_stats_features(
        pd.DataFrame(frame_data_LOG)
    ).values

    features_LOG["LOG_mnmd"] = features_LOG["LOG_mean"] - features_LOG["LOG_median"]

    # ------------ AR  statistical coefficients ---------------------
    if len(frame_data_LOG) > 7:
        [ar_coef_temp, var, reflec] = spectrum.aryule(frame_data_LOG, order=7)
        features_LOG.loc[:, "LOG_AR_coef_1":"LOG_AR_coef_7"] = ar_coef_temp
    else:
        features_LOG.loc[:, "LOG_AR_coef_1":"LOG_AR_coef_7"] = 0

    return features_LOG


# --------------------Complexity Analyis  -------------------------------------#
def coarse_graining(tau, signal):
    """Extract coarse-grained time series
    Args:
        signal: Time series
        tau: Scale factor
    Returns:
        Vector of coarse-grained time series with given scale factor
    """

    n = len(signal)
    b = int(np.fix(n / tau))

    temp = np.reshape(signal[0 : b * tau], (b, tau))
    cts = np.sum(temp, axis=1) / tau
    return cts


@jit("f8(f8[:], i4, f8)", nopython=True)
def _numba_sampen(x, order, r):
    """
    Fast evaluation of the sample entropy using Numba.
    """
    n = x.size
    n1 = n - 1
    order += 1
    order_dbld = 2 * order

    # Define threshold
    # r *= x.std()

    # initialize the lists
    run = [0] * n
    run1 = run[:]
    r1 = [0] * (n * order_dbld)
    a = [0] * order
    b = a[:]
    p = a[:]

    for i in range(n1):
        nj = n1 - i

        for jj in range(nj):
            j = jj + i + 1
            if abs(x[j] - x[i]) < r:
                run[jj] = run1[jj] + 1
                m1 = order if order < run[jj] else run[jj]
                for m in range(m1):
                    a[m] += 1
                    if j < n1:
                        b[m] += 1
            else:
                run[jj] = 0
        for j in range(order_dbld):
            run1[j] = run[j]
            r1[i + n * j] = run[j]
        if nj > order_dbld - 1:
            for j in range(order_dbld, nj):
                run1[j] = run[j]

    m = order - 1

    while m > 0:
        b[m] = b[m - 1]
        m -= 1

    b[0] = n * n1 / 2
    a = np.array([float(aa) for aa in a])
    b = np.array([float(bb) for bb in b])
    p = np.true_divide(a, b)
    return -np.log(p[-1])


def multiscale_entropy(signal, sample_length, tolerance=None, maxscale=None):
    """Calculate the Multiscale Entropy of the given time series considering
    different time-scales of the time series.
    Args:
        signal: Time series for analysis
        sample_length: Bandwidth or group of points
        tolerance: Tolerance (default = 0.1*std(signal))
    Returns:
        Vector containing Multiscale Entropy

    Note:
        The parameter 'sample_length' is equal to m + 1 in Ref[1].
    References:
        [1] http://en.wikipedia.org/wiki/Sample_Entropy
        [2] http://physionet.incor.usp.br/physiotools/sampen/
        [3] Madalena Costa, Ary Goldberger, CK Peng. Multiscale entropy analysis
            of biological signals
    """

    if tolerance is None:
        # we need to fix the tolerance at this level.
        # If it remains 'None' it will be changed in call to sample_entropy()
        sampen_tol = 0.2 * np.std(signal)

    else:
        sampen_tol = tolerance * np.std(signal)

    if maxscale is None:
        maxscale = 20

    mse = np.zeros(maxscale + 1)

    for i in range(0, maxscale):
        i = i + 1
        temp = coarse_graining(i, signal)
        # mse[i] = nolds.sampen(temp, sample_length, sampen_tol)
        mse[i] = _numba_sampen(temp, sample_length, sampen_tol)

    return mse[1:]


def MSE_verify_values(data_f):
    """
    Some outliers might cause the sample entropy calculation goes wrong and
    produce inf anf zero values. This function will dectect these invalid values
    and delete the rows of data with such error from the data frame.

    Input :  Dataframe stores the multiscale entropy
    Output : Clean dataframe
    """
    data_f = data_f[~data_f.isin([np.nan, np.inf, -np.inf, 0]).any(1)]
    return data_f


def compute_MSE_fixed_N(data, freq, sample_length, tolerance, N):
    """
    Compute MSE based on give values

    Input:
    data : Dataframe stores that specific events.
    Subject_ID : Avaliable subject ID for current events.
    sample_length, tolerance :  MSE calculation specfic parameters.
    N: Pre-defined data length with assumption that sampling frequncy is 50

    """
    small_margin = 0.75
    MSE_values = pd.DataFrame(
        np.nan, index=[0], columns=["MSE_scale_" + str(n) for n in range(1, 21, 1)]
    )

    if freq > 49:
        if len(data) < (small_margin * N):
            pass
            # print("Not enough data")
        elif len(data) >= N:
            data = data[3000:N]
            MSE_values.iloc[0, :] = multiscale_entropy(
                data.values, sample_length, tolerance, 20
            )
        else:
            MSE_values.iloc[0, :] = multiscale_entropy(
                data.values, sample_length, tolerance, 20
            )
    MSE_values = MSE_verify_values(MSE_values)

    return MSE_values


# --------  Define Features Generation Function  -----------------------#


def generate_feature(subject_info, sensor_data):
    status = True
    error_msg = None
    sample_rate = 50
    temp_age = subject_info["age"].values[0]
    temp_BMI = np.round(
        subject_info["weight"].values[0]
        / ((subject_info["height"].values[0] / 100) ** 2),
        3,
    )  # Height in cm

    if (
        (subject_info["gender"].values[0] == "female")
        or (subject_info["gender"].values[0] == "Female")
        or (subject_info["gender"].values[0] == "F")
    ):
        temp_gender = int(0)
    else:
        temp_gender = int(1)

    temp_demographic = pd.DataFrame(
        [temp_age, temp_BMI, temp_gender, subject_info["familyHistory"].values[0]],
        index=["age", "BMI", "Gender", "familyHistory"],
    ).T

    step = 1 / sample_rate

    features = pd.DataFrame()

    ## Detect outliers
    outlier_indx = detect_outlier(sensor_data)

    ## Find peaks and troughs
    peaks, troughs = detect_peaks_n_troughs(sensor_data, distance=10)

    ## Calculate PPI
    PPI = calculate_PPI(peaks, step)

    features = pd.DataFrame(np.nan, index=[0], columns=[])

    ## If there is not enough data. MSE will not work. And ensure these r minimal 300 PPI data
    small_margin = 0.75

    if (len(sensor_data) > (small_margin * N)) and (
        len(PPI) > min_num_PPI
    ):  # 240 is the Emprical minimal
        ## Calculate and assign feature values
        features = pd.concat([features, np.round(calculate_T_features(PPI), 4)], axis=1)

        features = pd.concat([features, np.round(calcualte_Poincare(PPI), 4)], axis=1)

        features = pd.concat([features, np.round(calcualte_sampen(PPI), 4)], axis=1)

        features = pd.concat([features, np.round(calcualte_DFA(PPI), 4)], axis=1)

        features = pd.concat([features, np.round(calculate_welch_freq(PPI), 4)], axis=1)

        features = pd.concat([features, np.round(calculate_AR_freq(PPI), 4)], axis=1)

        features = pd.concat(
            [
                features,
                np.round(calculate_hr_window_features(peaks, step, timeframe=10), 4),
            ],
            axis=1,
        )

        features = pd.concat(
            [
                features,
                extract_waveform_features(sensor_data, sample_rate, outlier_indx),
            ],
            axis=1,
        )

        features = pd.concat([features, calculate_KTE_features(sensor_data)], axis=1)

        features = pd.concat([features, calculate_LOG_features(sensor_data)], axis=1)

        features = pd.concat([features, temp_demographic], axis=1)

        ###### Append Second Eigan value of FPPG ###########
        features = pd.concat(
            [features, np.round(calculate_FPPG_Eigan_features(sensor_data), 4)], axis=1
        )

        ##### Add CWT features ######
        features = pd.concat(
            [features, np.round(calculate_CWT_features(sensor_data), 4)], axis=1
        )

        ###### Append MSE features
        mse = compute_MSE_fixed_N(sensor_data, freq, m, r, N)

        features = pd.concat([features, np.round(mse, 4)], axis=1)

    else:
        status = False
        features = pd.DataFrame()
        error_msg = "Not enough data or PPI values"
        return features, status, error_msg

    if (
        (temp_BMI > bmi_min)
        & (features["HR_min"].values[0] > hr_min)
        & ((temp_age > age_limit[0]) and (temp_age < age_limit[1]))
    ):
        return features, status, error_msg
    elif (temp_age < age_limit[0]) or (temp_age > age_limit[1]):
        status = False
        features = pd.DataFrame()
        error_msg = "Age is out of limit (18,100)"
        return features, status, error_msg
    else:
        status = False
        features = pd.DataFrame()
        error_msg = "Either BMI or Minimum HR is too low"
        return features, status, error_msg
