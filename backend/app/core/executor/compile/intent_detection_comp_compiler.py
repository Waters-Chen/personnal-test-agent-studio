#!/usr/bin/env python
# -*- coding: UTF-8 -*-
# Copyright (c) Huawei Technologies Co., Ltd. 2025-2025. All rights reserved.

from jiuwen.core.component.intent_detection_comp import IntentDetectionComponent, IntentDetectionConfig
from jiuwen.core.utils.prompt.template.template import Template
from app.core.executor.compile.llm_comp_compiler import parse_model_config


class IntentDetectionCompCompiler:

    def __init__(self, intent_detection_comp_config_dict: dict):
        self.intent_detection_comp_config_dict = intent_detection_comp_config_dict

    def compile(self):
        model_config = parse_model_config(self.intent_detection_comp_config_dict)

        template_dict = self.intent_detection_comp_config_dict.get('intent_detection_template')
        intent_detection_template = Template.parse_obj(template_dict)

        config = IntentDetectionConfig(
            user_prompt=self.intent_detection_comp_config_dict.get('user_prompt'),
            category_list=self.intent_detection_comp_config_dict.get('category_list'),
            intent_detection_template=intent_detection_template,
            category_name_list=self.intent_detection_comp_config_dict.get('category_name_list'),
            default_class=self.intent_detection_comp_config_dict.get('default_class'),
            enable_history=self.intent_detection_comp_config_dict.get('enable_history'),
            enable_input=self.intent_detection_comp_config_dict.get('enable_input'),
            chat_history_max_turn=self.intent_detection_comp_config_dict.get('chat_history_max_turn'),
            example_content=self.intent_detection_comp_config_dict.get('example_content'),
            overrideable=self.intent_detection_comp_config_dict.get('overrideable'),
            enableKnowledges=self.intent_detection_comp_config_dict.get('enableKnowledges'),
            enable_q2fewshot=self.intent_detection_comp_config_dict.get('enable_q2fewshot'),
            enable_validation=self.intent_detection_comp_config_dict.get('enable_validation'),
            recallThreshold=self.intent_detection_comp_config_dict.get('recallThreshold'),
            levenshtein_ration=self.intent_detection_comp_config_dict.get('levenshtein_ration'),
            q2label_few_shot_score=self.intent_detection_comp_config_dict.get('q2label_few_shot_score'),
            model=model_config,
        )
        return IntentDetectionComponent(config)
