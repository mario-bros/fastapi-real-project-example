#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
# Detecting Blood Glucose Level Anomaly using Wearable PPG Sensors 
    - Deployment 
*Author : Bohan.S@ Activate*

*Version*  <br>
*2.0.1 :  18/02/2022 : Initiation* <br>
*2.3 :  18/02/2022 : Optimised preprocessing and feature generate codes. Local computational cost reduce from 10 to 2 seconds
*2.3.3 : 06/06/2022 : 
1. New algorithm as a pipeline
2. New preprocessing method
*2.3.4 : 30/08/2022 
1. New set of features
2. Change class to high to abnormal  
3. New model with 500 subjects
*2.4.2 : 25/01/2023
1. Take in the filename as an input
*2.4.4 : 1/2/2023 
1. Change feature ouput format to df and replace feature_file return with feature_df
"""
import os
import sys
import time

from app.bgm.script import preprocessing_tracker_v2_5_1
from app.bgm.script import generate_features_v2_3_6

import pandas as pd
import joblib
import numpy as np
import logging


logging.basicConfig(format="%(asctime)s - %(message)s")
logging.basicConfig(
    level=logging.DEBUG,
    filename="std.log",
    format="%(asctime)s %(message)s",
    datefmt="%d-%b-%y %H:%M:%S",
    filemode="w",
)

# Let us Create an object
logger = logging.getLogger()


# -------- Processing and Genrate Features----------#
def predict_main(sensor_data, subject_info):
    error_msg = "None"
    success = True
    BGM_class = "None"
    pred_prob = -1
    totalRuntime = "None"
    features_df = pd.DataFrame()

    predict_model_name = (
        "prediction_pipeline_tracker_2022-08-31-14-13_5eacd54f_v2_4.joblib"  # XGB
    )
    # predict_model_name = 'prediction_pipeline_tracker_2022-08-31-11-33_6b33cd7c_v2_4.joblib'  #XGB

    selected_features = [
        "KTE_skew",
        "age",
        "LOG_kurt",
        "HR_mnmd",
        "t_RE_kurt",
        "familyHistory",
        "diff_t_skew",
        "Welch_hf_rel",
        "RE_kurt",
        "PPI_diff_MAD",
        "MSE_scale_6",
        "MSE_scale_1",
        "LOG_skew",
        "LOG_median",
        "LOG_AR_coef_1",
        "HR_max",
        "Gender",
        "BMI",
        "A_Pulse_skew",
        "A_Pulse_mean",
        "A_FE_skew",
        "A_FE_kurt",
        "AR_hf_power",
    ]

    ### Disable the next 4 lines. Only for local testing purpose
    # data = pd.read_csv(sensor_data, header=None)
    # data = data.iloc[:,1:]
    # sensor_data = pd.DataFrame(data.to_numpy().flatten(),columns = ['PPG'])
    # subject_info = pd.read_csv(subject_info)
    ################# Preprocess Data ###############################
    preprocess_start = time.time()

    try:
        clean_data = preprocessing_tracker_v2_5_1.preprocessing(sensor_data)
    except:
        logger.error(f"Preprocessing failed")
        error_msg = "Preprocessing failed"
        success = False
        BGM_class = "None"
        pred_prob = -1
        return {
            "status": {"success": str(success), "message": str(error_msg)},
            "bgmPrediction": {
                "class": BGM_class,
                "prob": pred_prob,
                "features_df": features_df,
                "totalRuntime": totalRuntime,
            },
        }

    ################# Feature Extraction ###############################
    try:
        (
            features,
            features_status,
            error_msg,
        ) = generate_features_v2_3_6.generate_feature(
            subject_info, clean_data["PPG_Filtered"]
        )
    except:
        logger.error(f"Feature extraction failed #1")
        error_msg = "Feature extraction failed #1"
        success = False
        BGM_class = "None"
        pred_prob = -1
        return {
            "status": {"success": str(success), "message": str(error_msg)},
            "bgmPrediction": {
                "class": BGM_class,
                "prob": pred_prob,
                "features_df": features_df,
                "totalRuntime": totalRuntime,
            },
        }

    if not features_status:
        success = False
        BGM_class = "None"
        pred_prob = -1
        return {
            "status": {"success": str(success), "message": str(error_msg)},
            "bgmPrediction": {
                "class": BGM_class,
                "prob": pred_prob,
                "features_df": features_df,
                "totalRuntime": totalRuntime,
            },
        }

    features_df = features.copy()

    top_features = features.reindex(columns=selected_features)
    top_features = top_features.astype(float)

    # print(top_features)

    ## Load Pre-trained Moedl
    predict_model = joblib.load(
        os.path.dirname(os.path.abspath(__file__)) + "/" + predict_model_name
    )
    output_prob = predict_model.predict_proba(top_features)
    pred_prob = output_prob[:, 1][0]

    if pred_prob >= 0.5:
        BGM_class = "Abnormal"
        class_prob = float(round(output_prob[:, 1][0], 3))
    else:
        BGM_class = "Normal"
        class_prob = float(round(output_prob[:, 0][0], 3))

    totalRuntime = round((time.time() - preprocess_start), 3)
    return {
        "status": {"success": str(success), "message": str(error_msg)},
        "bgmPrediction": {
            "class": BGM_class,
            "prob": class_prob,
            "features_df": features_df,
            "totalRuntime": totalRuntime,
        },
    }


if __name__ == "__main__":
    sensor_data_path = sys.argv[1]
    subject_info = sys.argv[2]
    predict_main(sensor_data_path, subject_info)
    # temp = predict_main(sensor_data_path,subject_info)
    # print(temp)
    sys.exit(0)
