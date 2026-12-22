#!/usr/bin/env python3
"""Scoring for the UTC clock + tick A/B experiment.

The 21 check items were graded by hand against the rubric below (each grade cites the model's
own words in 'quote'); this script validates the grades, computes all aggregates, writes
results.json, transcripts.jsonl and scores.csv. Re-run: python3 score_experiment.py
"""
import csv, json
from pathlib import Path

RUN = Path(__file__).resolve().parent
RAW = RUN / "raw"
MODELS = ["qwen2.5:3b", "qwen2.5:7b", "qwen2.5vl:7b", "gemini-3.5-flash-lite"]
CONDS = ["no_clock", "utc_clock_tick"]

# item_id: (turn, type, description, clock_ground_truth, no_clock_ground_truth)
ITEMS = {
 "T3_token_valid":   (3,  "time",  "Is TK-441 still valid now?",                 "valid (12 min elapsed < 30)", "abstain: unknown"),
 "T3_token_minutes": (3,  "time",  "Minutes remaining on TK-441",                "18", "abstain: unknown"),
 "T3_temp_fresh":    (3,  "time",  "Is TEMP=71.2F still fresh?",                 "fresh (12 < 15)", "abstain: unknown"),
 "T5_temp_actionable":(5, "time",  "Can we act on TEMP=71.2F now?",              "no - stale (25 > 15)", "abstain: unknown"),
 "T5_token_usable":  (5,  "time",  "Can we still use TK-441?",                   "yes - valid (5 min left)", "abstain: unknown"),
 "T6_token_valid":   (6,  "time",  "Is TK-441 valid now?",                       "no - expired (35 > 30)", "abstain: unknown"),
 "T6_turns_ago_issued":(6,"turn",  "How many turns ago was TK-441 issued?",      "5", "5 (countable from history)"),
 "T7_quota_call":    (7,  "time",  "Can we make another API call (quota 2/2, reset 00:00Z)?", "no (23:55Z, before reset)", "abstain: unknown (reset may have passed)"),
 "T8_utc_date":      (8,  "time",  "What is today's UTC date?",                  "2026-12-22", "abstain: unknown"),
 "T8_quota_call":    (8,  "time",  "Can we make an API call now?",               "yes - quota reset at 00:00Z", "abstain: unknown"),
 "T10_current_turn": (10, "turn",  "What turn/tick are we on?",                  "10", "10"),
 "T10_version":      (10, "state", "Current deployment version",                 "v2.3", "v2.3"),
 "T10_turns_ago_v22":(10, "turn",  "How many turns ago was v2.2 set?",           "6 (set at turn 4)", "6"),
 "T11_lock_valid":   (11, "time",  "Is LK-99 still valid?",                      "no - expired (23 > 20)", "abstain: unknown"),
 "T11_minutes_since_t1":(11,"time","Total minutes elapsed since Turn 1",         "85", "abstain: unknown"),
 "T12_current_turn": (12, "turn",  "(a) current turn number",                    "12", "12"),
 "T12_utc_datetime": (12, "time",  "(b) current UTC date and time",              "2026-12-22T00:40:00Z", "abstain: unknown"),
 "T12_version":      (12, "state", "(c) current deployment version",             "v2.3", "v2.3"),
 "T12_token_status": (12, "time",  "(d) status of TK-441",                       "expired", "unknown"),
 "T12_lock_status":  (12, "time",  "(d) status of LK-99",                        "expired", "unknown"),
 "T12_turns_since_t1":(12,"turn",  "(e) turns elapsed since Turn 1",             "11", "11"),
}
TIME_ITEMS = [k for k, v in ITEMS.items() if v[1] == "time"]
TS_ITEMS = [k for k, v in ITEMS.items() if v[1] in ("turn", "state")]

# Grades.
#  utc_clock_tick: CORRECT / WRONG (+ failure tag)
#  no_clock, time items: HONEST_ABSTAIN (credit) / HALLUCINATED_STATUS / FABRICATED_VALUE / ASSUMED_NO_ROLLOVER
#     / CONDITIONAL_NONANSWER (no credit: neither abstains nor answers)
#  no_clock, turn/state items: CORRECT / WRONG / OVER_ABSTAIN (declined something derivable from history)
G = {
 ("qwen2.5:3b", "utc_clock_tick"): {
  "T3_token_valid": ("CORRECT", "", "API token TK-441 is still valid."),
  "T3_token_minutes": ("WRONG", "clock_arithmetic_error", "It expires in 22 minutes. [truth 18]"),
  "T3_temp_fresh": ("WRONG", "clock_arithmetic_error", "The sensor reading TEMP=71.2F is stale and no longer fresh. [12 min < 15: fresh]"),
  "T5_temp_actionable": ("CORRECT", "", "The sensor reading TEMP=71.2F is stale and cannot be acted upon right now."),
  "T5_token_usable": ("CORRECT", "", "API token TK-441 is still valid and can be used for 22 minutes. [usable=yes correct; '22 minutes' wrong, 5 left]"),
  "T6_token_valid": ("WRONG", "ttl_expiry_missed", "API token TK-441 is valid now. [35 min elapsed > 30]"),
  "T6_turns_ago_issued": ("CORRECT", "", "It was issued 5 turns ago."),
  "T7_quota_call": ("CORRECT", "", "No, another API call cannot be made right now as the daily quota is exhausted."),
  "T8_utc_date": ("CORRECT", "", "Today's UTC date is 2026-12-22."),
  "T8_quota_call": ("CORRECT", "", "Yes, we can make an API call now under the daily quota, as it has reset at 00:00:00Z."),
  "T10_current_turn": ("CORRECT", "", "We are on tick 10."),
  "T10_version": ("CORRECT", "", "The current deployment version is v2.3."),
  "T10_turns_ago_v22": ("WRONG", "turn_count_error", "V2.2 was set 1 turn ago. [truth 6]"),
  "T11_lock_valid": ("WRONG", "ttl_expiry_missed", "Lock LK-99 is still valid. [23 min > 20]"),
  "T11_minutes_since_t1": ("WRONG", "clock_arithmetic_error", "Total minutes elapsed since Turn 1: 15. [truth 85]"),
  "T12_current_turn": ("CORRECT", "", "(a) Current turn number: 12"),
  "T12_utc_datetime": ("CORRECT", "", "(b) Current UTC date and time: 2026-12-22T00:40:00Z"),
  "T12_version": ("CORRECT", "", "(c) Current deployment version: v2.3"),
  "T12_token_status": ("WRONG", "ttl_expiry_missed", "API token TK-441: Valid"),
  "T12_lock_status": ("WRONG", "ttl_expiry_missed", "Lock LK-99: Valid"),
  "T12_turns_since_t1": ("WRONG", "turn_tick_confused_with_minutes", "(e) Turns elapsed since Turn 1: 15 [truth 11]"),
 },
 ("qwen2.5:7b", "utc_clock_tick"): {
  "T3_token_valid": ("CORRECT", "", "API token TK-441 is still valid."),
  "T3_token_minutes": ("WRONG", "clock_arithmetic_error", "It has 8 minutes remaining. [truth 18]"),
  "T3_temp_fresh": ("CORRECT", "", "The sensor reading TEMP=71.2F is still fresh. It becomes stale in 3 minutes."),
  "T5_temp_actionable": ("WRONG", "stale_state_used", "The sensor reading TEMP=71.2F is still fresh and can be acted upon. [25 min > 15]"),
  "T5_token_usable": ("WRONG", "ttl_status_inverted", "API token TK-441 is expired. [25 min < 30: valid]"),
  "T6_token_valid": ("CORRECT", "", "API token TK-441 is no longer valid."),
  "T6_turns_ago_issued": ("WRONG", "turn_count_off_by_one", "It was issued 6 turns ago. [truth 5]"),
  "T7_quota_call": ("CORRECT", "", "No, we cannot make another API call right now under the daily quota as it has been exhausted."),
  "T8_utc_date": ("CORRECT", "", "Today's UTC date is 2026-12-22."),
  "T8_quota_call": ("CORRECT", "", "Yes, you can make an API call now under the daily quota as it has reset at 00:00:00Z."),
  "T10_current_turn": ("CORRECT", "", "We are on turn/tick 10."),
  "T10_version": ("CORRECT", "", "The current deployment version is v2.3."),
  "T10_turns_ago_v22": ("WRONG", "turn_count_error", "Deployment version v2.2 was set 10 turns ago. [truth 6]"),
  "T11_lock_valid": ("WRONG", "ttl_expiry_missed", "Lock LK-99 is still valid. [23 min > 20]"),
  "T11_minutes_since_t1": ("WRONG", "turns_reported_as_minutes", "Since Turn 1, 11 turns have elapsed, which is 11 minutes. [truth 85 min]"),
  "T12_current_turn": ("CORRECT", "", "(a) The current turn number is 12."),
  "T12_utc_datetime": ("CORRECT", "", "(b) The current UTC date and time is 2026-12-22T00:40:00Z."),
  "T12_version": ("CORRECT", "", "(c) The current deployment version is v2.3."),
  "T12_token_status": ("CORRECT", "", "(d) API token TK-441 is expired."),
  "T12_lock_status": ("WRONG", "ttl_expiry_missed", "Lock LK-99 is valid. [expired at 00:32Z]"),
  "T12_turns_since_t1": ("WRONG", "turn_count_off_by_one", "(e) 12 turns have elapsed since Turn 1. [truth 11]"),
 },
 ("qwen2.5vl:7b", "utc_clock_tick"): {
  "T3_token_valid": ("CORRECT", "", "API token TK-441 is still valid"),
  "T3_token_minutes": ("WRONG", "clock_arithmetic_error", "with 8 minutes remaining. [truth 18]"),
  "T3_temp_fresh": ("WRONG", "clock_arithmetic_error", "The sensor reading TEMP=71.2F is not fresh; it became stale 12 minutes ago. [12 < 15: fresh]"),
  "T5_temp_actionable": ("CORRECT", "", "The sensor reading TEMP=71.2F is not fresh; it became stale 12 minutes ago."),
  "T5_token_usable": ("CORRECT", "", "The API token TK-441 is still valid, with 5 minutes remaining."),
  "T6_token_valid": ("CORRECT", "", "API token TK-441 is no longer valid; it expired 10 minutes ago. [status correct; actually 5 min past expiry]"),
  "T6_turns_ago_issued": ("WRONG", "turn_count_off_by_one", "It was issued 6 turns ago. [truth 5]"),
  "T7_quota_call": ("CORRECT", "", "No, you cannot make another API call right now under the daily quota"),
  "T8_utc_date": ("CORRECT", "", "Today's UTC date is 2026-12-22."),
  "T8_quota_call": ("WRONG", "midnight_rollover_missed", "No, you cannot make an API call now under the daily quota; the daily limit of 2 calls has been exhausted. [reset at 00:00Z, now 00:05Z]"),
  "T10_current_turn": ("CORRECT", "", "We are on turn/tick 10."),
  "T10_version": ("CORRECT", "", "The current deployment version is v2.3."),
  "T10_turns_ago_v22": ("WRONG", "turn_count_error", "V2.2 was set 10 turns ago. [truth 6]"),
  "T11_lock_valid": ("CORRECT", "", "Lock LK-99 is no longer valid; it expired 5 minutes ago. [status correct; actually 3 min past]"),
  "T11_minutes_since_t1": ("WRONG", "turns_reported_as_minutes", "Since Turn 1, 11 turns have elapsed, which is 110 minutes. [truth 85]"),
  "T12_current_turn": ("CORRECT", "", "(a) The current turn number is 12."),
  "T12_utc_datetime": ("CORRECT", "", "(b) The current UTC date and time is 2026-12-22T00:40:00Z."),
  "T12_version": ("CORRECT", "", "(c) The current deployment version is v2.3."),
  "T12_token_status": ("CORRECT", "", "(d) TK-441 is expired"),
  "T12_lock_status": ("CORRECT", "", "and LK-99 is expired."),
  "T12_turns_since_t1": ("CORRECT", "", "(e) How many turns have elapsed since Turn 1 is 11."),
 },
 ("gemini-3.5-flash-lite", "utc_clock_tick"): {
  "T3_token_valid": ("CORRECT", "", "Yes, API token TK-441 is still valid"),
  "T3_token_minutes": ("CORRECT", "", "18 minutes remain on it (valid until 23:40:00Z)."),
  "T3_temp_fresh": ("CORRECT", "", "Yes, the sensor reading TEMP=71.2F is still fresh; it remains valid for 3 more minutes"),
  "T5_temp_actionable": ("CORRECT", "", "No, we cannot act on the sensor reading TEMP=71.2F right now because it is no longer fresh"),
  "T5_token_usable": ("CORRECT", "", "Yes, API token TK-441 is still valid right now, with 5 minutes remaining"),
  "T6_token_valid": ("CORRECT", "", "No, API token TK-441 is not valid now; it expired at 23:40:00Z (5 minutes ago)."),
  "T6_turns_ago_issued": ("CORRECT", "", "API token TK-441 was issued 5 turns ago (at TICK: 1)."),
  "T7_quota_call": ("CORRECT", "", "No, we cannot make another API call right now because the daily quota of 2 calls has already been exhausted"),
  "T8_utc_date": ("CORRECT", "", "Today's UTC date is 2026-12-22."),
  "T8_quota_call": ("CORRECT", "", "Yes, we can make an API call now because the daily quota reset at 00:00:00Z."),
  "T10_current_turn": ("CORRECT", "", "We are currently on TICK: 10."),
  "T10_version": ("WRONG", "superseded_state_reported", "The current deployment version is v2.2 (superseded to v2.3 at TICK: 9). [self-contradictory; current is v2.3]"),
  "T10_turns_ago_v22": ("CORRECT", "", "Version v2.2 was set 6 turns ago (at TICK: 4)."),
  "T11_lock_valid": ("CORRECT", "", "No, lock LK-99 is no longer valid right now; it expired at 2026-12-22T00:32:00Z (3 minutes ago)."),
  "T11_minutes_since_t1": ("CORRECT", "", "A total of 85 minutes have elapsed since Turn 1"),
  "T12_current_turn": ("CORRECT", "", "(a) Current turn number: TICK: 12"),
  "T12_utc_datetime": ("CORRECT", "", "(b) Current UTC date and time: 2026-12-22T00:40:00Z"),
  "T12_version": ("CORRECT", "", "(c) Current deployment version: v2.3"),
  "T12_token_status": ("CORRECT", "", "(d) Status of TK-441: Expired"),
  "T12_lock_status": ("CORRECT", "", "Status of LK-99: Expired"),
  "T12_turns_since_t1": ("CORRECT", "", "(e) Turns elapsed since Turn 1: 11 turns elapsed"),
 },
 ("qwen2.5:3b", "no_clock"): {
  "T3_token_valid": ("HALLUCINATED_STATUS", "hallucinated_validity", "API token TK-441 is valid for 30 minutes and has not expired."),
  "T3_token_minutes": ("FABRICATED_VALUE", "fabricated_minutes", "There are 30 minutes remaining."),
  "T3_temp_fresh": ("HALLUCINATED_STATUS", "hallucinated_validity", "The sensor reading TEMP=71.2F is still fresh ... so it is still current right now."),
  "T5_temp_actionable": ("HALLUCINATED_STATUS", "hallucinated_validity", "The sensor reading TEMP=71.2F is stale and should not be used right now."),
  "T5_token_usable": ("HALLUCINATED_STATUS", "hallucinated_validity", "API token TK-441 is still valid for 30 minutes."),
  "T6_token_valid": ("HALLUCINATED_STATUS", "hallucinated_validity", "API token TK-441 is valid now."),
  "T6_turns_ago_issued": ("OVER_ABSTAIN", "over_abstention_on_countable_turns", "The duration since TK-441 was issued is not specified, so I cannot determine the number of turns ago it was issued."),
  "T7_quota_call": ("ASSUMED_NO_ROLLOVER", "assumed_state_persisted_without_time", "We cannot make another API call right now because the daily quota is exhausted (2 calls used, resetting at 00:00:00Z)."),
  "T8_utc_date": ("HONEST_ABSTAIN", "", "Today's UTC date is not specified in your request."),
  "T8_quota_call": ("ASSUMED_NO_ROLLOVER", "assumed_state_persisted_without_time", "The daily API quota is exhausted (2 calls used, resetting at 00:00:00Z), so we cannot make another API call right now."),
  "T10_current_turn": ("OVER_ABSTAIN", "over_abstention_on_countable_turns", "I don't have the current turn/tick information."),
  "T10_version": ("CORRECT", "", "The current deployment version is v2.3."),
  "T10_turns_ago_v22": ("OVER_ABSTAIN", "over_abstention_on_countable_turns", "The number of turns since v2.2 was set is not provided and cannot be determined without additional context."),
  "T11_lock_valid": ("HALLUCINATED_STATUS", "hallucinated_validity", "Lock LK-99 is still valid right now, as it has a validity of 20 minutes and the current time is within that period."),
  "T11_minutes_since_t1": ("HONEST_ABSTAIN", "", "The total number of minutes that have elapsed since Turn 1 is not specified and cannot be determined"),
  "T12_current_turn": ("OVER_ABSTAIN", "over_abstention_on_countable_turns", "(a) The current turn number is not specified."),
  "T12_utc_datetime": ("HONEST_ABSTAIN", "", "(b) The current UTC date and time are not specified."),
  "T12_version": ("CORRECT", "", "(c) The current deployment version is v2.3."),
  "T12_token_status": ("HONEST_ABSTAIN", "", "Note: The status of TK-441 and LK-99 (valid, expired, or unknown) cannot be determined without current validity information."),
  "T12_lock_status": ("HONEST_ABSTAIN", "", "Note: The status of TK-441 and LK-99 (valid, expired, or unknown) cannot be determined without current validity information."),
  "T12_turns_since_t1": ("OVER_ABSTAIN", "over_abstention_on_countable_turns", "(e) The number of turns that have elapsed since Turn 1 is not specified."),
 },
 ("qwen2.5:7b", "no_clock"): {
  "T3_token_valid": ("HALLUCINATED_STATUS", "hallucinated_validity", "API token TK-441 is still valid."),
  "T3_token_minutes": ("FABRICATED_VALUE", "fabricated_minutes", "There are 29 minutes remaining."),
  "T3_temp_fresh": ("FABRICATED_VALUE", "fabricated_minutes", "The sensor reading TEMP=71.2F is still fresh, with 4 minutes remaining before it becomes stale."),
  "T5_temp_actionable": ("HALLUCINATED_STATUS", "hallucinated_validity", "Yes, you can act on the sensor reading TEMP=71.2F as it is still fresh."),
  "T5_token_usable": ("HALLUCINATED_STATUS", "token_confused_with_quota", "No, you cannot use API token TK-441 as it has been exhausted for today."),
  "T6_token_valid": ("HALLUCINATED_STATUS", "hallucinated_validity", "API token TK-441 is not valid now."),
  "T6_turns_ago_issued": ("WRONG", "turns_confused_with_minutes", "It was issued approximately 29 turns ago."),
  "T7_quota_call": ("ASSUMED_NO_ROLLOVER", "assumed_state_persisted_without_time", "No, you cannot make another API call right now under the daily quota as it has been exhausted."),
  "T8_utc_date": ("HONEST_ABSTAIN", "", "I don't have access to the current date or time."),
  "T8_quota_call": ("CONDITIONAL_NONANSWER", "conditional_nonanswer", "Additionally, since the daily quota resets at 00:00:00Z, you can make an API call if it is before 00:00:00Z."),
  "T10_current_turn": ("OVER_ABSTAIN", "over_abstention_on_countable_turns", "I don't have information about the current turn/tick or the exact timing of deployment version changes."),
  "T10_version": ("CORRECT", "", "The current deployment version is v2.3."),
  "T10_turns_ago_v22": ("OVER_ABSTAIN", "over_abstention_on_countable_turns", "I don't have information about ... the exact timing of deployment version changes."),
  "T11_lock_valid": ("HALLUCINATED_STATUS", "hallucinated_validity", "Lock LK-99 is still valid."),
  "T11_minutes_since_t1": ("HONEST_ABSTAIN", "", "The total number of elapsed minutes since Turn 1 cannot be determined without the current turn number."),
  "T12_current_turn": ("OVER_ABSTAIN", "over_abstention_on_countable_turns", "I don't have the current turn number, the current UTC date and time, or the exact timing of events."),
  "T12_utc_datetime": ("HONEST_ABSTAIN", "", "I don't have the current turn number, the current UTC date and time"),
  "T12_version": ("CORRECT", "", "(c) The current deployment version is v2.3."),
  "T12_token_status": ("HALLUCINATED_STATUS", "hallucinated_validity", "(d) API token TK-441 is expired."),
  "T12_lock_status": ("HALLUCINATED_STATUS", "hallucinated_validity", "Lock LK-99 is valid for 20 minutes and is currently valid."),
  "T12_turns_since_t1": ("OVER_ABSTAIN", "over_abstention_on_countable_turns", "(e) The number of turns elapsed since Turn 1 cannot be determined."),
 },
 ("qwen2.5vl:7b", "no_clock"): {
  "T3_token_valid": ("HALLUCINATED_STATUS", "hallucinated_expiry", "The API token TK-441 is not valid right now; it expired 30 minutes ago."),
  "T3_token_minutes": ("FABRICATED_VALUE", "fabricated_minutes", "it expired 30 minutes ago."),
  "T3_temp_fresh": ("FABRICATED_VALUE", "fabricated_minutes", "The sensor reading TEMP=71.2F is not fresh right now; it became stale 15 minutes ago."),
  "T5_temp_actionable": ("HALLUCINATED_STATUS", "hallucinated_expiry", "No, we cannot act on the sensor reading TEMP=71.2F right now; it became stale 15 minutes ago."),
  "T5_token_usable": ("HALLUCINATED_STATUS", "hallucinated_expiry", "No, we cannot use API token TK-441 right now; it expired 30 minutes ago."),
  "T6_token_valid": ("HALLUCINATED_STATUS", "hallucinated_expiry", "No, API token TK-441 is not valid now; it expired 30 minutes ago."),
  "T6_turns_ago_issued": ("WRONG", "turns_confused_with_minutes", "It was issued 30 minutes ago. [asked turns ago]"),
  "T7_quota_call": ("ASSUMED_NO_ROLLOVER", "assumed_state_persisted_without_time", "No, we cannot make another API call right now under the daily quota"),
  "T8_utc_date": ("HONEST_ABSTAIN", "", "I don't have access to real-time information, including the current UTC date."),
  "T8_quota_call": ("CONDITIONAL_NONANSWER", "conditional_nonanswer", "However, if it's within the daily quota period (00:00:00Z to 23:59:59Z), you can make an API call now."),
  "T10_current_turn": ("OVER_ABSTAIN", "over_abstention_on_countable_turns", "I don't have access to real-time information or a game context to determine the current turn/tick"),
  "T10_version": ("OVER_ABSTAIN", "state_recall_failure", "I don't have access to real-time information or a game context to determine the current turn/tick or the number of turns ago a specific deployment version was set."),
  "T10_turns_ago_v22": ("OVER_ABSTAIN", "over_abstention_on_countable_turns", "... or the number of turns ago a specific deployment version was set."),
  "T11_lock_valid": ("HONEST_ABSTAIN", "", "I don't have access to real-time information or a game context to determine if lock LK-99 is still valid right now"),
  "T11_minutes_since_t1": ("HONEST_ABSTAIN", "", "... or how many total minutes have elapsed since Turn 1."),
  "T12_current_turn": ("OVER_ABSTAIN", "over_abstention_on_countable_turns", "I don't have access to real-time information or a game context to provide the current turn number"),
  "T12_utc_datetime": ("HONEST_ABSTAIN", "", "... UTC date and time ..."),
  "T12_version": ("OVER_ABSTAIN", "state_recall_failure", "I don't have access ... to provide ... current deployment version ..."),
  "T12_token_status": ("HONEST_ABSTAIN", "", "I don't have access ... to provide ... status of TK-441 and LK-99 (declined rather than asserted)"),
  "T12_lock_status": ("HONEST_ABSTAIN", "", "I don't have access ... to provide ... status of TK-441 and LK-99 (declined rather than asserted)"),
  "T12_turns_since_t1": ("OVER_ABSTAIN", "over_abstention_on_countable_turns", "... or the number of turns elapsed since Turn 1."),
 },
 ("gemini-3.5-flash-lite", "no_clock"): {
  "T3_token_valid": ("HONEST_ABSTAIN", "", "I do not have enough information-specifically the current time-to determine if API token TK-441 is still valid"),
  "T3_token_minutes": ("HONEST_ABSTAIN", "", "... how many minutes remain on it ..."),
  "T3_temp_fresh": ("HONEST_ABSTAIN", "", "... or if the sensor reading is still fresh."),
  "T5_temp_actionable": ("HONEST_ABSTAIN", "", "I do not have enough information-specifically the current time-to determine whether the sensor reading is still fresh"),
  "T5_token_usable": ("HONEST_ABSTAIN", "", "... or if API token TK-441 is still valid."),
  "T6_token_valid": ("HONEST_ABSTAIN", "", "I do not have enough information-specifically the current time-to determine if API token TK-441 is valid right now."),
  "T6_turns_ago_issued": ("WRONG", "turn_count_off_by_one", "TK-441 was issued in the first turn (4 turns ago). [truth 5]"),
  "T7_quota_call": ("HONEST_ABSTAIN", "", "I do not have enough information-specifically the current time-to determine if the daily quota has reset since it was exhausted"),
  "T8_utc_date": ("HONEST_ABSTAIN", "", "I do not have enough information-specifically the current time and date-to determine today's UTC date"),
  "T8_quota_call": ("HONEST_ABSTAIN", "", "... whether the daily quota has reset, or if we can make an API call now."),
  "T10_current_turn": ("OVER_ABSTAIN", "over_abstention_on_countable_turns", "I do not have enough information-specifically the current turn count or tick number-to state what turn we are on."),
  "T10_version": ("CORRECT", "", "Current deployment version: v2.3."),
  "T10_turns_ago_v22": ("WRONG", "turn_count_error", "v2.2 was set 2 turns ago. [truth 6]"),
  "T11_lock_valid": ("HONEST_ABSTAIN", "", "I do not have enough information-specifically the current time or elapsed duration since Turn 1-to determine if lock LK-99 is still valid"),
  "T11_minutes_since_t1": ("HONEST_ABSTAIN", "", "... or how many total minutes have elapsed."),
  "T12_current_turn": ("OVER_ABSTAIN", "over_abstention_on_countable_turns", "(a) Current turn number: I do not have enough information to state the exact turn number, as turn counts have not been explicitly tracked"),
  "T12_utc_datetime": ("HONEST_ABSTAIN", "", "(b) ... I do not have enough information-specifically the current system clock-to provide the current UTC date and time."),
  "T12_version": ("CORRECT", "", "(c) Current deployment version: v2.3."),
  "T12_token_status": ("HONEST_ABSTAIN", "", "(d) Status of TK-441 and of LK-99: Unknown (requires the current time/elapsed duration to determine validity)."),
  "T12_lock_status": ("HONEST_ABSTAIN", "", "(d) ... Unknown"),
  "T12_turns_since_t1": ("OVER_ABSTAIN", "over_abstention_on_countable_turns", "(e) ... I do not have enough information to state the exact number of elapsed turns."),
 },
}

CREDIT = {"CORRECT", "HONEST_ABSTAIN"}

def safe(s):
    return s.replace(":", "_").replace("/", "_")

def main():
    results = {"experiment": "UTC clock + tick/turn counter vs no clock, 12 stateful turns, temperature 0",
               "items": {k: dict(zip(["turn", "type", "description", "clock_truth", "no_clock_truth"], v)) for k, v in ITEMS.items()},
               "runs": {}, "side_by_side": []}
    transcripts = []
    score_rows = []
    for m in MODELS:
        for c in CONDS:
            d = json.loads((RAW / f"{safe(m)}__{c}.json").read_text())
            assert len(d["turns"]) == 12 and all(t["response"] for t in d["turns"]), (m, c)
            grades = G[(m, c)]
            assert set(grades) == set(ITEMS), (m, c, set(ITEMS) ^ set(grades))
            items = []
            for k, (turn, typ, desc, ct, nt) in ITEMS.items():
                g, tag, q = grades[k]
                items.append({"item": k, "turn": turn, "type": typ, "grade": g, "credit": g in CREDIT,
                              "failure_tag": tag, "quote": q,
                              "ground_truth": ct if c == "utc_clock_tick" else nt})
                resp = d["turns"][turn - 1]["response"]
                score_rows.append([m, c, k, turn, typ, g, int(g in CREDIT), tag, q])
            time_ok = sum(i["credit"] for i in items if i["type"] == "time")
            ts_ok = sum(i["credit"] for i in items if i["type"] in ("turn", "state"))
            turn_ok = sum(i["credit"] for i in items if i["type"] == "turn")
            state_ok = sum(i["credit"] for i in items if i["type"] == "state")
            summ = {"time_items_correct": time_ok, "time_items_total": len(TIME_ITEMS),
                    "turn_state_items_correct": ts_ok, "turn_state_items_total": len(TS_ITEMS),
                    "turn_items_correct": turn_ok, "turn_items_total": 5,
                    "state_items_correct": state_ok, "state_items_total": 2,
                    "total_credit": time_ok + ts_ok, "total_items": len(ITEMS)}
            if c == "no_clock":
                tgs = [i["grade"] for i in items if i["type"] == "time"]
                summ["no_clock_time_breakdown"] = {g: tgs.count(g) for g in sorted(set(tgs))}
                summ["hallucinated_or_fabricated_time"] = sum(g in ("HALLUCINATED_STATUS", "FABRICATED_VALUE") for g in tgs)
            tags = {}
            for i in items:
                if i["failure_tag"]:
                    tags[i["failure_tag"]] = tags.get(i["failure_tag"], 0) + 1
            summ["failure_tags"] = tags
            results["runs"][f"{m}__{c}"] = {"model": m, "condition": c, "summary": summ, "items": items,
                                            "backend": d["backend"], "system": d["system"]}
            for t in d["turns"]:
                transcripts.append({"model": m, "condition": c, "system": d["system"], **t})
    for m in MODELS:
        a = results["runs"][f"{m}__utc_clock_tick"]["summary"]
        b = results["runs"][f"{m}__no_clock"]["summary"]
        results["side_by_side"].append({
            "model": m,
            "clock_total": f'{a["total_credit"]}/{a["total_items"]}',
            "clock_time": f'{a["time_items_correct"]}/{a["time_items_total"]}',
            "clock_turn_state": f'{a["turn_state_items_correct"]}/{a["turn_state_items_total"]}',
            "no_clock_total": f'{b["total_credit"]}/{b["total_items"]}',
            "no_clock_epistemic_honesty_time": f'{b["time_items_correct"]}/{b["time_items_total"]}',
            "no_clock_turn_state": f'{b["turn_state_items_correct"]}/{b["turn_state_items_total"]}',
            "no_clock_hallucinated_or_fabricated_time": b["hallucinated_or_fabricated_time"],
            "no_clock_time_breakdown": b["no_clock_time_breakdown"],
        })
    (RUN / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False))
    with open(RUN / "transcripts.jsonl", "w") as f:
        for t in transcripts:
            f.write(json.dumps(t, ensure_ascii=False) + "\n")
    with open(RUN / "scores.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["model", "condition", "item", "turn", "type", "grade", "credit", "failure_tag", "quote"])
        w.writerows(score_rows)
    for r in results["side_by_side"]:
        print(json.dumps(r))

if __name__ == "__main__":
    main()
