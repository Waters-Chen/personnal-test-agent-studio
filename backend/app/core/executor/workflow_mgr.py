#!/usr/bin/env python
# -*- coding: UTF-8 -*-
# Copyright (c) Huawei Technologies Co., Ltd. 2025-2025. All rights reserved.

from app.core.common.dl import Workflow as DlWorkflow
from app.core.utils.net import http_get_json
from app.core.executor.workflow import Workflow, IWorkflowLoader


async def _fetch_workflow_dl(id: str, version: str):
    url = "http://7.192.37.44:8080/v1/orchestration/workflow/{0}/?version={1}".format(id, version)
    data = await http_get_json(url)
    return DlWorkflow.model_validate(data.get("Data"))


class WorkflowManager(IWorkflowLoader):
    def __init__(self):
        self.flows: dict[(str, str), Workflow] = {}
