@echo off
title CodeBuddy Gateway - py-test
cd /d D:\599663\tylaChoi\py-test
echo Starting CodeBuddy Gateway (WeCom)...
echo Working directory: %cd%
codebuddy --remote-control wecom --bg --name gateway
echo Gateway started in background.
