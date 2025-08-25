#!/usr/bin/env python
# -*- coding: UTF-8 -*-
# Copyright (c) Huawei Technologies Co., Ltd. 2025-2025. All rights reserved.

from jiuwen.core.component.questioner_comp import QuestionerConfig, FieldInfo
from app.core.executor.compile.llm_comp_compiler import parse_model_config


class QuestionerCompCompiler:

    def __init__(self, questioner_comp_config_dict: dict):
        self.questioner_comp_config_dict = questioner_comp_config_dict

    def compile(self):
        model_config = parse_model_config(self.questioner_comp_config_dict)

        field_infos: list[FieldInfo] = []
        for field_info_dict in self.questioner_comp_config_dict.get('field_names'):
            field_info = FieldInfo(
                field_name=field_info_dict['field_name'],
                description=field_info_dict['description'],
                cn_field_name=field_info_dict['cn_field_name'],
                required=field_info_dict['required'],
                default_value=field_info_dict['default_value']
            )

            field_infos.append(field_info)

        questioner_comp_config = QuestionerConfig(
            model=model_config,
            response_type=self.questioner_comp_config_dict['response_type'],
            question_content=self.questioner_comp_config_dict['question_content'],

        )
