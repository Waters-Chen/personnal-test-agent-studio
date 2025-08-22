#!/usr/bin/env python
# -*- coding: UTF-8 -*-
# Copyright (c) Huawei Technologies Co., Ltd. 2025-2025. All rights reserved.

from enum import Enum
from typing import Optional, Any, Dict, List

from pydantic import BaseModel, AliasChoices, Field


class AgentType(Enum):
    ReAct = "react"
    Workflow = "workflow"
    Undefined = "undefined"


class BaseModelInfo(BaseModel):
    api_key: Optional[str] = Field("", validation_alias=AliasChoices("apiKey", "api_key"),
                                   serialization_alias="apiKey")
    api_base: Optional[str] = Field("", validation_alias=AliasChoices("apiBase", "api_base"),
                                    serialization_alias="apiBase")
    model_name: str = Field("", validation_alias=AliasChoices("modelName", "model_name", "model"),
                            serialization_alias="modelName")
    temperature: float = Field(0.1, validation_alias=AliasChoices("temperature"),
                               serialization_alias="temperature")
    top_p: float = Field(0.1, validation_alias=AliasChoices("topP", "top_p"), serialization_alias="topP")
    streaming: bool = Field(False, validation_alias=AliasChoices("streaming", "stream"),
                            serialization_alias="streaming")
    timeout: float = Field(0.1, alias="timeout")


class ModelConfig(BaseModel):
    model_provider: str = Field("", validation_alias=AliasChoices("modelProvider", 'model_provider'),
                                serialization_alias="modelProvider")
    model_info: BaseModelInfo = Field(default_factory=BaseModel,
                                      validation_alias=AliasChoices("modelInfo", 'model_info'),
                                      serialization_alias='modelInfo')


class BaseInfo(BaseModel):
    id: str = Field("", alias="id")
    version: Optional[str] = Field("", alias="version")

    name: Optional[str] = Field("", alias="name")
    description: Optional[str] = Field("", alias="description")


class ToolSchema(BaseModel):
    inputs: Dict[str, Any] = Field(default_factory=dict, alias="inputs")
    outputs: Dict[str, Any] = Field(default_factory=dict, alias='outputs')
    configs: Optional[Dict[str, Any]] = Field(default_factory=dict, alias='configs')


class PluginSchema(ToolSchema):
    pass


class WorkflowSchema(ToolSchema):
    pass


class Agent(BaseInfo):
    agent_type: AgentType = Field(AgentType.ReAct, alias="agenttype")
    configs: Optional[Dict[str, Any]] = Field(default_factory=dict, alias='configs')
    plugins: Optional[PluginSchema] = Field(default_factory=list, alias='plugins')
    workflows: list[WorkflowSchema] = Field(default_factory=list, alias='workflows')


class ConstrainConfig(BaseModel):
    reserved_max_chat_rounds: int = Field(10, alias="reservedMaxChatRounds")
    max_iterations: int = Field(5, alias="maxIteration")


class ReactAgent(Agent):
    model: Optional[ModelConfig] = Field(default=None)
    prompt_tempplate_name: str = Field(default="react_system_prompt", alias="promptTempplateName")
    prompt_template: List[Dict] = Field(default_factory=list)
    constrain: ConstrainConfig = Field(default=ConstrainConfig(), alias="constraint")


class WorkflowAgent(Agent):
    pass


class Branch(BaseModel):
    branch_id: str = Field(alias="branchId")
    bool_expression: str = Field(alias="boolExpression")
    catalog: Optional[str] = Field("", alias="catalog")


class Component(BaseInfo):
    type: str = Field("", alias="type")
    typeVersion: Optional[str] = Field("", alias="typeVersion")
    inputs: Dict[str, Any] = Field(default_factory=dict, alias='inputs')
    outputs: Dict[str, Any] = Field(default_factory=dict, alias='outputs')
    branches: Optional[List[Branch]] = Field(default_factory=list, alias='branches')
    configs: Optional[Dict[str, Any]] = Field(default_factory=dict, alias='configs')
    referenceIR: Dict[str, Any] = Field(default_factory=dict, alias='referenceIR')


class Connection(BaseModel):
    source: str = Field("", alias="source")
    branchId: Optional[str] = Field("", alias="branchId")
    target: str = Field("", alias="target")


class BaseFlow(BaseModel):
    start_id: list = Field('', alias='source')
    end_id: list = Field(alias='endId')
    components: List[Component] = Field(alias='components')
    connections: List[Connection] = Field(alias='connections')


class Workflow(BaseFlow, BaseInfo):
    configs: Optional[Dict[str, Any]] = Field(default_factory=dict, alias='configs')


class LoopBody(BaseFlow):
    pass
