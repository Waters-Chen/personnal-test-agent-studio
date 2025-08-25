#!/usr/bin/env python
# -*- coding: UTF-8 -*-
# Copyright (c) Huawei Technologies Co., Ltd. 2025-2025. All rights reserved.

from jiuwen.core.component.common.configs.model_config import ModelConfig
from jiuwen.core.component.llm_comp import LLMCompConfig
from jiuwen.core.utils.llm.base import BaseModelInfo


def parse_model_config(llm_comp_config_dict: dict) -> ModelConfig:
    base_model_info_dict = llm_comp_config_dict['model']['model_info']
    base_model_info = BaseModelInfo(
        model_name=base_model_info_dict['model_name'],
        api_base=base_model_info_dict['api_base'],
        api_key=base_model_info_dict['api_key'],
        temperature=base_model_info_dict['temperature'],
        top_p=base_model_info_dict['top_p'],
        timeout=base_model_info_dict['timeout'],
    )

    model_config_dict = llm_comp_config_dict['model']
    model_config = ModelConfig(
        model_provider=model_config_dict['model_provider'],
        model_info=base_model_info,
    )
    return model_config


class LLMCompCompiler:

    def __init__(self, llm_comp_config_dict: dict):
        self.llm_comp_config_dict = llm_comp_config_dict

    def compile(self):
        model_config = parse_model_config(self.llm_comp_config_dict)

        llm_comp_config = LLMCompConfig(
            model=model_config,
            template_content=self.llm_comp_config_dict['template_content'],
            response_format=self.llm_comp_config_dict['response_format'],
            output_config=self.llm_comp_config_dict['output_config'],
        )

        return LLMCompCompiler(llm_comp_config)
