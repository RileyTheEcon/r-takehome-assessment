# -*- coding: utf-8 -*-
"""
Created on Mon Aug  3 19:37:10 2026

@author: RC
"""





# ================================ LIBRARIES ================================ #

#import os
#import json
#import time
from pathlib import Path

import numpy  as np
import pandas as pd
import matplotlib.pyplot as plt

try:
    from . import RileysLibrary as rc   # running as part of the conlon_assessment package
except ImportError:
    import RileysLibrary as rc          # running directly as a script (e.g. Spyder's Run File)
#

PROJECT_TOP = Path(__file__).resolve().parents[2]
DATA_DIR    = PROJECT_TOP / 'data'
WORKER_DATA = DATA_DIR / 'worker_outcomes.csv'
COURSE_DATA = DATA_DIR / 'course_options.csv'
CHART_DIR   = PROJECT_TOP / 'src' / 'conlon_assessment' / 'charts/'
TABLE_DIR   = PROJECT_TOP / 'src' / 'conlon_assessment' / 'tables/'
EXPORT_DIR  = PROJECT_TOP / 'src' / 'conlon_assessment' / 'temp/'

# Data-dictionary-stated bounds; anything else numeric is only checked for
# a sane sign since no stated bound exists
RANGE_CHECKS = {
    'course_options.csv': [
        ('interest_score',                1,  5),
        ('career_alignment_score',        1,  5),
        ('historical_satisfaction_score', 1,  5),
        ('effort_hours_week',             0,  np.inf),
        ('display_rank',                  1,  np.inf),
    ],
    'worker_outcomes.csv': [
        ('baseline_assessment',           0,  100),
        ('post_assessment',               0,  100),
        ('course_satisfaction',           1,  5),
        ('unemployment_duration_months',  0,  np.inf),
        ('prior_monthly_wage',            0,  np.inf),
        ('monthly_wage_6m',               0,  np.inf),
        ('total_earnings_6m',             0,  np.inf),
    ],
}

# =========================================================================== #





# ================================ FUNCTIONS ================================ #
def _check_ranges(df, bounds, label, log) :
    # DRY helper for the "variable ranges fall w/in expectations" check
    for col, low, high in bounds :
        values = df[col].dropna()
        bad    = values[(values < low) | (values > high)]
        if len(bad) :
            log.print(f"  {label}.{col}: {len(bad)} value(s) outside [{low}, {high}]")
            df.loc[bad.index, col] = np.nan
        else :
            log.print(f"  {label}.{col}: OK, within [{low}, {high}]")
    #   end for
    return df
#   end _check_ranges
#
def _boxplot_by_arm(df, value_col, title, filename, log) :
    # DRY helper shared by every box-and-whiskers-by-arm chart
    grouped = df.groupby('catalog_arm')[value_col]
    labels  = sorted(grouped.groups.keys())
    groups  = [grouped.get_group(a).dropna().values for a in labels]

    fig, ax = plt.subplots()
    ax.boxplot(groups, tick_labels=labels)
    ax.set_title(title)
    ax.set_ylabel(value_col)
    fig.savefig(CHART_DIR / filename)
    plt.close(fig)
    log.print(f"  wrote {CHART_DIR / filename}")
#   end _boxplot_by_arm
#
def _barchart_by_arm(df, value_col, title, filename, log) :
    # DRY helper shared by every rate-by-arm bar chart
    rates = df.groupby('catalog_arm')[value_col].mean().sort_index()

    fig, ax = plt.subplots()
    ax.bar(rates.index.astype(str), rates.values)
    ax.set_title(title)
    ax.set_ylabel(f"mean {value_col}")
    fig.savefig(CHART_DIR / filename)
    plt.close(fig)
    log.print(f"  wrote {CHART_DIR / filename}")
#   end _barchart_by_arm
#
def main () :
    #   Initialize console log
    ''' Note to Claude Code
        Instead of using print(...), please use sessionLog.print(...)
        Please try to keep code D.R.Y.
    '''
    sessionLog = rc.logger(writeTo=f"{PROJECT_TOP / 'log'}/")
    sessionLog.print(__doc__)



    #   STEP 0: EDA
    # import WORKER_DATA and COURSE_DATA as pandas DataFrames
    worker_df = pd.read_csv(WORKER_DATA)
    course_df = pd.read_csv(COURSE_DATA)

    ## Verify basic data assumptions
    ### Check for data type violations
    # print the current type of each column
    sessionLog.print("worker_outcomes.csv dtypes:\n", worker_df.dtypes)
    sessionLog.print("course_options.csv dtypes:\n", course_df.dtypes)

    ### Check for missing data
    # print the count of empty entries in each row
    for label, df in [('worker_outcomes.csv', worker_df), ('course_options.csv', course_df)] :
        row_missing = df.isna().sum(axis=1)
        sessionLog.print(
            f"{label}: distribution of empty-field counts per row (fields_missing -> n_rows):\n",
            row_missing.value_counts().sort_index(),
        )
    #   end for

    ### Check for ID integrity
    # ensure that id column(s) uniquely identify rows
    dup_worker = worker_df['worker_id'].duplicated().sum()
    sessionLog.print(f"worker_outcomes.csv: {dup_worker} duplicate worker_id value(s)")

    dup_option = course_df.duplicated(subset=['worker_id', 'course_id']).sum()
    sessionLog.print(f"course_options.csv: {dup_option} duplicate (worker_id, course_id) pair(s)")
    #   -- 12 dupes found in worker_outcomes.csv and 40 in course_options.csv
    #   -- removing dupes
    worker_df = worker_df.drop_duplicates()
    course_df = course_df.drop_duplicates()


    ### Check that variable ranges fall w/in expectations
    # check that all numeric variables fall within their data-dictionary-stated bounds
    sessionLog.print("course_options.csv range checks:")
    course_df = _check_ranges(course_df, RANGE_CHECKS['course_options.csv'], 'course_options', sessionLog)
    sessionLog.print("worker_outcomes.csv range checks:")
    worker_df = _check_ranges(worker_df, RANGE_CHECKS['worker_outcomes.csv'], 'worker_outcomes', sessionLog)
    
    

    ## Verify sampling assumptions
    ### Check observation balance across categories
    # print count for each catalog arm
    worker_arms = course_df.drop_duplicates('worker_id')[['worker_id', 'catalog_arm']]
    sessionLog.print("Workers per catalog arm:\n", worker_arms['catalog_arm'].value_counts())

    # print count for each skill family
    sessionLog.print("Course options per skill family:\n", course_df['course_skill_family'].value_counts())

    # print number of choices presented per treatment
    options_per_worker = course_df.groupby(['catalog_arm', 'worker_id']).size()
    sessionLog.print(
        "Options presented per worker, by arm:\n",
        options_per_worker.groupby('catalog_arm').describe(),
    )

    ### Check that only one course was chose per treatment
    # check that `chosen` sums to 1 across all worker-IDs
    chosen_counts = course_df.groupby('worker_id')['chosen'].sum()
    bad_chosen    = chosen_counts[chosen_counts != 1]
    sessionLog.print(
        f"{len(bad_chosen)} worker(s) with `chosen` summing to something other than 1 "
        "(0 = no course chosen, >1 = multiple courses chosen)"
    )
    if len(bad_chosen) :
        sessionLog.print("Distribution of bad `chosen` sums:\n", bad_chosen.value_counts())
    #   endif

    ### Check that `chosen` agrees across both files
    # merge on worker-ID and check that the chosen course matches across files
    chosen_in_options = (
        course_df[course_df['chosen']]
        .drop_duplicates('worker_id')
        .set_index('worker_id')['course_id']
        .rename('course_id_from_options')
    )
    chosen_in_outcomes = (
        worker_df.set_index('worker_id')['chosen_course_id']
        .rename('course_id_from_outcomes')
    )
    chosen_compare = chosen_in_options.to_frame().join(chosen_in_outcomes, how='outer')
    chosen_mismatch = chosen_compare[
        chosen_compare['course_id_from_options'] != chosen_compare['course_id_from_outcomes']
    ]
    sessionLog.print(
        f"{len(chosen_mismatch)} worker(s) where the chosen course disagrees (or is missing) "
        "between course_options.csv and worker_outcomes.csv"
    )


    ## Examine variable distributions
    ### Create variables
    # create variable `skill_growth` equal to assessment score after minus assessment score before
    worker_df['skill_growth'] = worker_df['post_assessment'] - worker_df['baseline_assessment']

    # create variable `wage_growth` equal to wages after minus wages before--if after is empty, then assign 0
    worker_df['wage_growth'] = np.where(
        worker_df['monthly_wage_6m'].isna(),
        0,
        worker_df['monthly_wage_6m'] - worker_df['prior_monthly_wage'],
    )

    # bring the per-worker catalog arm onto worker_df for the by-arm charts/table below
    worker_df = worker_df.merge(worker_arms, on='worker_id', how='left')

    ### Create and export charts
    CHART_DIR.mkdir(parents=True, exist_ok=True)

    # create a box-and-whiskers plot for course_satisfaction by arm, export to CHART_DIR
    _boxplot_by_arm(worker_df, 'course_satisfaction', 'Course Satisfaction by Catalog Arm',
                     'course_satisfaction_by_arm.png', sessionLog)

    # create a bar chart for completion by arm, export to CHART_DIR
    _barchart_by_arm(worker_df, 'completed', 'Completion Rate by Catalog Arm',
                      'completion_by_arm.png', sessionLog)

    # create a box-and-whiskers plot for skill_growth by arm, export to CHART_DIR
    _boxplot_by_arm(worker_df, 'skill_growth', 'Skill Growth by Catalog Arm',
                     'skill_growth_by_arm.png', sessionLog)

    # create a bar chart for employed by arm, export to CHART_DIR
    _barchart_by_arm(worker_df, 'employed_6m', 'Employment Rate (6m) by Catalog Arm',
                      'employed_by_arm.png', sessionLog)

    # create a box-and-whiskers plot for wage_growth by arm, export to CHART_DIR
    _boxplot_by_arm(worker_df, 'wage_growth', 'Wage Growth by Catalog Arm',
                     'wage_growth_by_arm.png', sessionLog)

    ### Create and print crosstabs table
    # create and print a "Table 1" for our study export as a .csv to TABLE_DIR
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    table1 = worker_df.groupby('catalog_arm').agg(
        n_workers                        = ('worker_id', 'count'),
        mean_unemployment_duration_months= ('unemployment_duration_months', 'mean'),
        mean_prior_monthly_wage          = ('prior_monthly_wage', 'mean'),
        mean_baseline_assessment         = ('baseline_assessment', 'mean'),
        completion_rate                  = ('completed', 'mean'),
        mean_skill_growth                = ('skill_growth', 'mean'),
        employment_rate_6m               = ('employed_6m', 'mean'),
        mean_wage_growth                 = ('wage_growth', 'mean'),
    )
    sessionLog.print("Table 1 (baseline characteristics & outcomes by arm):\n", table1)
    table1.to_csv(TABLE_DIR / 'table1_by_arm.csv')


    ## Export
    # export the now cleaned dataframes to EXPORT_DIR, append "_cleaned" to the file names, index=None
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    worker_df.to_csv(EXPORT_DIR / 'worker_outcomes_cleaned.csv', index=None)
    course_df.to_csv(EXPORT_DIR / 'course_options_cleaned.csv', index=None)

#   end
# =========================================================================== #





# =================================== MAIN ================================== #
if __name__ == "__main__" :
    main()
    
#   endif
# =========================================================================== #




