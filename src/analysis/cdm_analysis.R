# Context-dependent memory in the real world (Choi et al., 2025)
# OSF contributors: Hyungwook Yim, Sunwoo Moon, and Kawon Kim.
# Source: https://osf.io/wy5hv/files/3szu7
# CC BY-NC-SA 4.0: https://creativecommons.org/licenses/by-nc-sa/4.0/
# Adaptation: omitted inline results and CSV exports, edited comments and spacing.
# Input data are available separately through the study archive.

######## 0. Load Libraries & Data #################
library(moonBook)
library(ggplot2)
library(dplyr)
library(lme4)
library(effsize)
library(fit.models)
library(lmerTest)

test_sub <- read.csv("data.csv",
                     header = TRUE)

###############################################
############ 1. DESCRIPTIVE STAT ##############
###############################################

### 1-1. Descriptive Statistics ###
subject_ids <- unique(test_sub$subject_id)
sub_result_df <- data.frame(subject_id = character(),
                            correct_count = integer(),
                            incorrect_count = integer(),
                            total_count = integer(),
                            accuracy = numeric(),
                            rt = numeric(),
                            conf_rating = numeric(),
                            conf_rt = numeric(),
                            stringsAsFactors = FALSE)

for (subject_id in subject_ids) {
  subject_data <- test_sub[test_sub$subject_id == subject_id, ]

  correct_count <- sum(subject_data$response == 1)
  incorrect_count <- sum(subject_data$response == 0)
  total_count <- correct_count + incorrect_count
  accuracy <- (correct_count / total_count) * 100
  rt <- mean(subject_data$resp_map_rt)
  conf_rating <- mean(subject_data$resp_conf)
  conf_rt <- mean(subject_data$resp_conf_rt)

  new_row <- data.frame(subject_id = subject_id,
                        correct_count = correct_count,
                        incorrect_count = incorrect_count,
                        total_count = total_count,
                        accuracy = accuracy,
                        rt = rt,
                        conf_rating = conf_rating,
                        conf_rt = conf_rt)

  sub_result_df <- rbind(sub_result_df, new_row)
}

sub_result_df <- sub_result_df[order(sub_result_df$accuracy), ]

mean(sub_result_df$accuracy)
sd(sub_result_df$accuracy)

mean(sub_result_df$rt)
sd(sub_result_df$rt)

mean(sub_result_df$conf_rating)
sd(sub_result_df$conf_rating)

mean(sub_result_df$conf_rt)
sd(sub_result_df$conf_rt)

### 1-2. result summary table (conf & context) ###
grouped_data <- group_by(test_sub, subject_id)

summary_table <- summarise(grouped_data,
                           Congruent_count = sum(context == "Congruent"),
                           Incongruent_count = sum(context == "Incongruent"),
                           Congruent_mean_response = mean(response[context == "Congruent"]),
                           Incongruent_mean_response = mean(response[context == "Incongruent"]),
                           Conf_mean_1 = mean(response[resp_conf == "1"]),
                           Conf_mean_2 = mean(response[resp_conf == "2"]),
                           Conf_mean_3 = mean(response[resp_conf == "3"]),
                           Conf_mean_4 = mean(response[resp_conf == "4"]),
                           Conf_mean_5 = mean(response[resp_conf == "5"]))

print(summary_table)

##############################################
############ 2. CDM EFFECT & CF ##############
##############################################

### 2-1. CDM effect (context slope) -- location context ###
m_cdm_full <- glmer(response ~ context  + (1|subject_id),
                    data = test_sub, family = "binomial")
summary(m_cdm_full)

m_cdm_reduced<- glmer(response ~ 1  + (1|subject_id),
                      data = test_sub, family = "binomial")
summary(m_cdm_reduced)

anova(m_cdm_full, m_cdm_reduced)

m_cdm_slope_full <- glmer(response ~ context  + (1 + context|subject_id),
                          data = test_sub, family = "binomial")
summary(m_cdm_slope_full)

m_cdm_slope_reduced <- glmer(response ~ 1  + (1 + context|subject_id),
                             data = test_sub, family = "binomial")
summary(m_cdm_slope_reduced)

anova(m_cdm_slope_full, m_cdm_slope_reduced)

# CDM effect size #
cohen.d(response ~ context, data=test_sub)

# confidence intervals #
confint(m_cdm_slope_full, parm="beta_")

### 2-2. Confidence rating analysis, family=binomial ###
m_cf_full <- glmer(response ~ resp_conf  + (1|subject_id),
                   data = test_sub, family = "binomial")
summary(m_cf_full)

m_cf_reduced <- glmer(response ~ 1 + (1|subject_id),
                      data = test_sub, family = "binomial")
summary(m_cf_reduced)

anova(m_cf_full, m_cf_reduced)

# confidence intervals #
confint(m_cf_full, parm="beta_")

### 2-3. CDM effect -- time context (continuous variables) ###
### date_interval_2: when they received the question (loc_time) - time in the question (cue_time) ###

m_interval_full <- glmer(response ~ date_interval_2 + (1|subject_id),
                         data = test_sub, family="binomial")
summary(m_interval_full)

m_interval_reduced<- glmer(response ~ 1  + (1|subject_id),
                           data = test_sub, family = "binomial")
summary(m_interval_reduced)

anova(m_interval_full, m_interval_reduced)

### confidence intervals ###
confint(m_interval_full, parm="beta_")

###############################################
############ 3. FREQUENCY EFFECT ##############
###############################################

### 3-1. Interaction effect of sp_label_freq ###
m_cdm_freq <- glmer(response ~ context * sp_label_freq_x + (1|subject_id),
                    data = test_sub, family = "binomial")
summary(m_cdm_freq)

### 3-2. Models (included scaled frequency) ###
m_cdm_freq_scaled_full <- glmer(response ~ context * sp_label_freq_scaled + (1|subject_id),
                                data = test_sub, family = "binomial")
summary(m_cdm_freq_scaled_full)

m_cdm_freq_scaled_reduced <- glmer(response ~ context + sp_label_freq_scaled + (1|subject_id),
                                   data = test_sub, family = "binomial")
summary(m_cdm_freq_scaled_reduced)

m_cdm_freq_scaled_base <- glmer(response ~ 1 + (1|subject_id),
                                data = test_sub, family = "binomial")
summary(m_cdm_freq_scaled_base)

anova(m_cdm_freq_scaled_full, m_cdm_freq_scaled_reduced)
anova(m_cdm_freq_scaled_full, m_cdm_freq_scaled_base)

# confidence intervals #
confint(m_cdm_freq_scaled_full, parm="beta_")

### 3-3. Frequency category ###

## 3-3-1. Split into high/low categories ##
high_freq <- subset(test_sub, sp_label_freq_category == 'high')
low_freq <- subset(test_sub, sp_label_freq_category == 'low')

## 3-3-2. CDM effect interaction w/ high freq ##
m_cdm_high_freq <- glmer(response ~ context  + (1|subject_id),
                         data = high_freq, family = "binomial")
summary(m_cdm_high_freq)

# CDM effect size #
cohen.d(response ~ context, data=high_freq)

# confidence intervals #
confint(m_cdm_high_freq, parm="beta_")

## 3-3-3. CDM effect interaction w/ low freq ##
m_cdm_low_freq <- glmer(response ~ context  + (1|subject_id),
                        data = low_freq, family = "binomial")
summary(m_cdm_low_freq)

# CDM effect size #
cohen.d(response ~ context, data=low_freq)

# confidence intervals #
confint(m_cdm_low_freq, parm="beta_")

##############################################
############ 4. TEMPORAL EFFECT ##############
##############################################

### 4-1. Scale after_start_length ###
test_sub$after_start_length_scaled <- scale(test_sub$after_start_length)

### 4-2. GLM models (temporal dynamics * CDM) ###
m_after_length_cdm_full <- glmer(response ~ after_start_length_scaled * context + (1|subject_id),
                                 data = test_sub, family="binomial")
summary(m_after_length_cdm_full)

m_after_length_cdm_reduced <- glmer(response ~ after_start_length_scaled + context +
                                      (1|subject_id), data = test_sub, family="binomial")
summary(m_after_length_cdm_reduced)

m_after_length_cdm_base <- glmer(response ~ 1 + (1|subject_id), data = test_sub, family="binomial")
summary(m_after_length_cdm_base)

anova(m_after_length_cdm_full, m_after_length_cdm_reduced)
anova(m_after_length_cdm_full, m_after_length_cdm_base)

# confidence intervals #
confint(m_after_length_cdm_full, parm="beta_")

### 4-3. same/diff location context ###

## 4-3-1. Split into same/diff location context ##
same_loc <- subset(test_sub, context == "Congruent")
diff_loc <- subset(test_sub, context == "Incongruent")

## 4-3-2. same location context ##
m_after_length_same <- glmer(response ~ after_start_length_scaled + (1|subject_id),
                             data = same_loc, family = "binomial")
summary(m_after_length_same)

# confidence intervals #
confint(m_after_length_same, parm="beta_")

## 4-3-3. diff location context ##
m_after_length_diff <- glmer(response ~ after_start_length_scaled + (1|subject_id),
                             data = diff_loc, family = "binomial")
summary(m_after_length_diff)

# confidence intervals #
confint(m_after_length_diff, parm="beta_")

### 4-4. CDM (temporal dynamics) * frequency effect ###

## 4-4-1. GLMER models (3-way interactions) ##
m_after_length_freq_full <- glmer(response ~ after_start_length_scaled * context * sp_label_freq_scaled +
                                    (1|subject_id), data = test_sub, family="binomial")
summary(m_after_length_freq_full)

m_after_length_freq_reduced <- glmer(response ~ after_start_length_scaled + context + sp_label_freq_scaled +
                                       (1|subject_id), data = test_sub, family="binomial")
summary(m_after_length_freq_reduced)

m_after_length_freq_base <- glmer(response ~ 1 + (1|subject_id), data = test_sub, family="binomial")
summary(m_after_length_freq_base)

anova(m_after_length_freq_full, m_after_length_freq_reduced)
anova(m_after_length_freq_full, m_after_length_freq_base)

# confidence intervals #
confint(m_after_length_freq_full, parm="beta_")

### 4-5. High/low freq category ###

## 4-5-1. Split into high/low categories ##
high_freq <- subset(test_sub, sp_label_freq_category == 'high')
low_freq <- subset(test_sub, sp_label_freq_category == 'low')

## 4-5-2. Scale after_start_length ##
high_freq$after_start_length_scaled <- scale(high_freq$after_start_length)
low_freq$after_start_length_scaled <- scale(low_freq$after_start_length)

# Check the range of the data
min(high_freq$after_start_length)
max(high_freq$after_start_length)
min(low_freq$after_start_length)
max(low_freq$after_start_length)

# convert back to raw data (from scaled)
mean(high_freq$after_start_length)
sd(high_freq$after_start_length)
mean(low_freq$after_start_length)
sd(low_freq$after_start_length)

high_zero_point = (0 - mean(high_freq$after_start_length))/sd(high_freq$after_start_length)
low_zero_point = (0 - mean(low_freq$after_start_length))/sd(low_freq$after_start_length)
high_max_point = (max(high_freq$after_start_length) - mean(high_freq$after_start_length))/sd(high_freq$after_start_length)
low_max_point = (max(low_freq$after_start_length) - mean(low_freq$after_start_length))/sd(low_freq$after_start_length)

# scaled to raw converters
highConvert <- function(val){
  return((val - mean(high_freq$after_start_length))/sd(high_freq$after_start_length) )
}

lowConvert <- function(val){
  return((val - mean(low_freq$after_start_length))/sd(low_freq$after_start_length) )
}

## 4-5-3. Temporal dynamics * CDM effect (high freq) ##
m_temp_high_freq <- glmer(response ~ after_start_length_scaled * context  + (1|subject_id),
                          data = high_freq, family = "binomial")
summary(m_temp_high_freq)

# confidence intervals #
confint(m_temp_high_freq, parm="beta_")

## 4-5-4. temporal dynamics * CDM effect (low freq) ##
m_temp_low_freq <- glmer(response ~ after_start_length_scaled * context  + (1|subject_id),
                         data = low_freq, family = "binomial")
summary(m_temp_low_freq)

# confidence intervals #
confint(m_temp_low_freq, parm="beta_")

#### Additional analyses
### Confidence rating as a function of frequency and context congruency
resp_conf_m0 <- lmer(resp_conf ~ (1|subject_id),
           data = test_sub)

resp_conf_m1 <- lmer(resp_conf ~ sp_label_freq_scaled + (1|subject_id),
           data = test_sub)
summary(resp_conf_m1)
anova(resp_conf_m1, resp_conf_m0)
confint(resp_conf_m1, parm="beta_")

resp_conf_m2 <- lmer(resp_conf ~ context + (1|subject_id),
           data = test_sub)
summary(resp_conf_m2)
anova(resp_conf_m2, resp_conf_m0)
confint(resp_conf_m2, parm="beta_")
