# -*- coding: utf-8 -*-
"""
Created on Mon Aug  3 19:37:20 2026

@author: RC
"""





# ================================ LIBRARIES ================================ #

#import os
#import json
#import time
from pathlib import Path

import numpy  as np
import pandas as pd
import patsy
#import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
from statsmodels.discrete.conditional_models import ConditionalLogit
from statsmodels.stats.outliers_influence import variance_inflation_factor

try:
    from . import RileysLibrary as rc   # run as `uv run ...`
except ImportError:
    import RileysLibrary as rc          # run as singleton (in IDE)
#

PROJECT_TOP  = Path(__file__).resolve().parents[2]
CLEAN_DIR    = PROJECT_TOP / 'src' / 'conlon_assessment' / 'temp'
WORKER_CLEAN = CLEAN_DIR / 'worker_outcomes_cleaned.csv'
COURSE_CLEAN = CLEAN_DIR / 'course_options_cleaned.csv'
TABLE_DIR    = PROJECT_TOP / 'src' / 'conlon_assessment' / 'tables/'

# Columns that are semantically True/False and may carry NaN, so they need the
# nullable "boolean" dtype rather than plain bool (which can't hold NaN) or
# object (which pandas falls back to whenever a T/F column has any NaN)
BOOL_COLS = {
    'worker_outcomes.csv': ['completed', 'employed_6m'],
    'course_options.csv':  ['schedule_compatible', 'chosen'],
}

# Pre-treatment: fixed/measured before random arm assignment and before the
# worker's choice, so safe to use as choice-model predictors.
# Excluded on purpose: `catalog_arm` is the treatment itself, and
# `display_rank` is mechanically produced by `catalog_arm` rather than being
# a baseline characteristic (that's exactly what caused the separation in
# Table 2 -- rank is a function of the treatment, not a pre-treatment control).
PRETREATMENT_WORKER_VARS = [
    'target_skill_family', 'unemployment_duration_months',
    'prior_monthly_wage', 'baseline_assessment',
]
PRETREATMENT_OPTION_VARS = [
    'interest_score', 'career_alignment_score',
    'historical_satisfaction_score', 'effort_hours_week',
    'schedule_compatible', 'course_skill_family',
]

# =========================================================================== #





# ================================ FUNCTIONS ================================ #
def main () :
    #   Initialize console log
    sessionLog = rc.logger()
    sessionLog.print(__doc__)
    
    ## Import
    # import "cleaned" data from '\src\conlon_assessment\'
    worker_df = pd.read_csv(WORKER_CLEAN)
    course_df = pd.read_csv(COURSE_CLEAN)

    # ensure NaNs imported correctly
    # `to_csv` wrote blanks for NaN, and `read_csv` treats blanks as NaN by
    # default, so a plain re-import should already round-trip missingness
    # correctly -- confirm against the one domain rule we know must hold
    sessionLog.print("worker_outcomes_cleaned.csv NaN counts:\n", worker_df.isna().sum())
    sessionLog.print("course_options_cleaned.csv NaN counts:\n", course_df.isna().sum())
    assert (worker_df['monthly_wage_6m'].isna() == ~worker_df['employed_6m']).all(), \
        "monthly_wage_6m should be missing iff employed_6m is False"

    # ensure T/F Bools imported correctly
    # columns with no NaN (e.g. `chosen`) round-trip as bool automatically,
    # but any T/F column with a NaN (e.g. `schedule_compatible`) round-trips
    # as generic `object` instead -- cast all of them to the nullable
    # "boolean" dtype explicitly so every T/F column behaves consistently
    worker_df[BOOL_COLS['worker_outcomes.csv']] = (
        worker_df[BOOL_COLS['worker_outcomes.csv']].astype('boolean')
    )
    course_df[BOOL_COLS['course_options.csv']] = (
        course_df[BOOL_COLS['course_options.csv']].astype('boolean')
    )
    sessionLog.print(
        "worker_outcomes.csv bool column dtypes:\n",
        worker_df[BOOL_COLS['worker_outcomes.csv']].dtypes,
    )
    sessionLog.print(
        "course_options.csv bool column dtypes:\n",
        course_df[BOOL_COLS['course_options.csv']].dtypes,
    )



    ## Q1: What appears to influence workers' course choices?
    ### Check dependent variable separation
    # generate crosstab of chosen==1 by arm and rank
    choice_xtab = pd.crosstab(
        index=[course_df['catalog_arm'], course_df['display_rank']],
        columns=course_df['chosen'],
    )
    sessionLog.print("Table 2 (chosen counts by arm and display_rank):\n", choice_xtab)

    # export the previous table as table2.csv to TABLE_DIR
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    choice_xtab.to_csv(TABLE_DIR / 'table2.csv')

    ### Identify pre-treatment covariates and check for problematic correlations
    sessionLog.print("Pre-treatment worker-level vars:", PRETREATMENT_WORKER_VARS)
    sessionLog.print("Pre-treatment option-level vars:", PRETREATMENT_OPTION_VARS)

    # `career_match` is a pre-treatment derived flag (course's skill family
    # equals the worker's stated target), included alongside the raw
    # pre-treatment numerics to check whether it duplicates `career_alignment_score`
    pretreat = course_df.merge(
        worker_df[['worker_id', 'target_skill_family']], on='worker_id', how='left'
    )
    pretreat['career_match'] = (
        pretreat['course_skill_family'] == pretreat['target_skill_family']
    ).astype(int)

    corr_cols   = ['interest_score', 'career_alignment_score',
                   'historical_satisfaction_score', 'effort_hours_week', 'career_match']
    corr_matrix = pretreat[corr_cols].corr()
    sessionLog.print("Table 3a (pre-treatment option-level correlation matrix):\n", corr_matrix.round(3))

    vif_data = pretreat[corr_cols].dropna().assign(const=1)
    vif = pd.Series(
        [variance_inflation_factor(vif_data.values, i) for i in range(len(corr_cols))],
        index=corr_cols,
        name='VIF',
    )
    sessionLog.print("Table 3b (pre-treatment option-level VIFs):\n", vif.round(1))

    corr_matrix.to_csv(TABLE_DIR / 'table3a_pretreatment_correlations.csv')
    vif.to_csv(TABLE_DIR / 'table3b_pretreatment_vif.csv')


    ### Feature engineer
    # create interact term for Arm & Rank; however, group Popular&Ranks 4-8
    # together -- Table 2 showed popular_rank6/7/8 are perfectly separated
    # (0 choices out of 2000) and rank4/5 are nearly so (23 and 3 choices),
    # so those five ranks are pooled into one bucket for `popular` only
    course_df['arm_rank'] = np.where(
        (course_df['catalog_arm'] == 'popular') & (course_df['display_rank'] >= 4),
        'popular_rank4-8',
        course_df['catalog_arm'] + '_rank' + course_df['display_rank'].astype(str),
    )

    ### Fit model for `chosen`
    model_df = course_df.merge(
        worker_df[['worker_id'] + PRETREATMENT_WORKER_VARS], on='worker_id', how='left'
    )
    model_df['chosen'] = model_df['chosen'].astype(int)

    model_formula = (
        "chosen ~ 0 + C(arm_rank) + C(target_skill_family) "
        "+ unemployment_duration_months + prior_monthly_wage + baseline_assessment "
        "+ C(course_skill_family)"
    )

    # fit a pooled logit with SD grouped by worker_id, suppress intercept so we
    # can include all interaction terms, include pre-treatment worker
    # attributes, and C(course_skill_family)
    pooled_fit = smf.logit(model_formula, data=model_df).fit(
        cov_type='cluster', cov_kwds={'groups': model_df['worker_id']}, disp=False,
    )
    sessionLog.print("Pooled logit for `chosen` (cluster-robust SE by worker_id):\n", pooled_fit.summary())
    pooled_fit.summary2().tables[1].to_csv(TABLE_DIR / 'table4a_pooled_logit.csv')

    # fit a conditional logit with suppressed intercept, include our
    # interaction terms, pre-treatment worker attributes and C(course_skill_family)
    y, X = patsy.dmatrices(model_formula, data=model_df, return_type='dataframe')
    try :
        cond_fit = ConditionalLogit(y, X, groups=model_df['worker_id']).fit(disp=False, maxiter=100)
        sessionLog.print("Conditional logit for `chosen` (fixed effect per worker_id):\n", cond_fit.summary())
        cond_fit.summary2().tables[1].to_csv(TABLE_DIR / 'table4b_conditional_logit.csv')
    except Exception as exc :
        sessionLog.print(
            "Conditional logit failed to converge:", repr(exc),
            "\n  This is a real identification problem, not a code bug. A conditional "
            "logit conditions out each worker's fixed effect using only within-worker "
            "variation, but target_skill_family/unemployment_duration_months/"
            "prior_monthly_wage/baseline_assessment never vary across a worker's own 8 "
            "option rows, so they carry zero information in this specification and leave "
            "the Hessian singular. Several (arm_rank x course_skill_family) cells are "
            "also empty or near-empty, which produces quasi-complete separation even "
            "after the worker-level terms are dropped. The pooled logit above is the "
            "usable estimate for now; the conditional logit needs a narrower "
            "specification (drop the worker-level terms, and/or collapse course_skill_family "
            "or arm_rank further) before it can converge.",
        )
    #   endtry
    
    
    
    ## Q2: How do the randomized catalog orderings affect ... outcomes?
    # worker_df already carries `catalog_arm`, `skill_growth`, and `wage_growth`
    # (merged/engineered back in eda.py), so Q2 is one row per worker -- no
    # within-worker clustering needed here, unlike the Q1 choice models

    # `matches_skill_family`: did the COURSE THE WORKER ACTUALLY CHOSE match
    # their stated target_skill_family (worker-level analogue of the
    # option-level `career_match` flag used in the Table 3 diagnostics)
    chosen_skill_family = (
        course_df.drop_duplicates('course_id')[['course_id', 'course_skill_family']]
        .rename(columns={'course_id': 'chosen_course_id', 'course_skill_family': 'chosen_skill_family'})
    )
    worker_df = worker_df.merge(chosen_skill_family, on='chosen_course_id', how='left')
    worker_df['matches_skill_family'] = (
        worker_df['chosen_skill_family'] == worker_df['target_skill_family']
    ).astype(int)

    worker_df['completed']   = worker_df['completed'].astype(int)
    worker_df['employed_6m'] = worker_df['employed_6m'].astype(int)

    q2_rhs = (
        "C(catalog_arm, Treatment(reference='popular')) + C(target_skill_family) "
        "+ unemployment_duration_months + prior_monthly_wage + baseline_assessment "
        "+ matches_skill_family"
    )

    ### Fit model for `completion`
    # fit logit model with C(catalog_arm) where `popular` is the reference
    # category, include pre-treatment worker attributes, and `matches_skill_family`
    completion_fit = smf.logit(f"completed ~ {q2_rhs}", data=worker_df, missing='drop').fit(
        cov_type='HC1', disp=False,
    )
    sessionLog.print("Completion logit (arm vs `popular`):\n", completion_fit.summary())
    completion_fit.summary2().tables[1].to_csv(TABLE_DIR / 'table5a_completion_logit.csv')

    ### Fit model for `employment`
    # fit logit model with C(catalog_arm) where `popular` is the reference
    # category, include pre-treatment worker attributes, and `matches_skill_family`
    employment_fit = smf.logit(f"employed_6m ~ {q2_rhs}", data=worker_df, missing='drop').fit(
        cov_type='HC1', disp=False,
    )
    sessionLog.print("Employment (6m) logit (arm vs `popular`):\n", employment_fit.summary())
    employment_fit.summary2().tables[1].to_csv(TABLE_DIR / 'table5b_employment_logit.csv')

    ### Fit model for `wage_growth`
    # fit regression model with C(catalog_arm) where `popular` is the
    # reference category, include pre-treatment worker attributes, and `matches_skill_family`
    wage_growth_fit = smf.ols(f"wage_growth ~ {q2_rhs}", data=worker_df, missing='drop').fit(
        cov_type='HC1',
    )
    sessionLog.print("Wage growth OLS (arm vs `popular`):\n", wage_growth_fit.summary())
    wage_growth_fit.summary2().tables[1].to_csv(TABLE_DIR / 'table5c_wage_growth_ols.csv')

    ### Fit model for `skill_growth`
    # fit regression model with C(catalog_arm) where `popular` is the
    # reference category, include pre-treatment worker attributes, and `matches_skill_family`
    skill_growth_fit = smf.ols(f"skill_growth ~ {q2_rhs}", data=worker_df, missing='drop').fit(
        cov_type='HC1',
    )
    sessionLog.print("Skill growth OLS (arm vs `popular`):\n", skill_growth_fit.summary())
    skill_growth_fit.summary2().tables[1].to_csv(TABLE_DIR / 'table5d_skill_growth_ols.csv')



    ## Q3: See `report.ipynb`


#   end
# =========================================================================== #





# =================================== MAIN ================================== #
if __name__ == "__main__" :
    main()
    
#   endif
# =========================================================================== #




