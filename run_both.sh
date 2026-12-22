#!/bin/bash
D=/path/to; cd $D/issue6535_restart_without_smearing
T=$D/cp2k_master TAG=current_master NPAR=5 ./run_cases.sh > run_current_master.log 2>&1
T=$D/cp2k_pr_6535 TAG=pull_request NPAR=8 ./run_cases.sh > run_pull_request.log 2>&1
echo CLAUDE_BOTH_DONE > run_both.done
