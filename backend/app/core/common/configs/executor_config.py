#!/usr/bin/env python
# -*- coding: UTF-8 -*-
# Copyright (c) Huawei Technologies Co., Ltd. 2025-2025. All rights reserved.

import os
import yaml
from collections import OrderedDict


def ordered_yaml_load(stream, yaml_loader=yaml.SafeLoader,
                      object_pairs_hook=OrderedDict):
    class OrderedLoader(yaml_loader):
        pass

    def _construct_mapping(loader, node):
        loader.flatten_mapping(node)
        return object_pairs_hook(loader.construct_pair(node))

    OrderedLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
                                  _construct_mapping)

    return yaml.load(stream, OrderedLoader)


class DictConfig:
    def __init__(self, **kwargs):
        self.update(**kwargs)

    def update(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)

    def __getattr__(self, name):
        return None


class ExecutorConfig():
    def __init__(self, config_path):
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Config file '{config_path}' not found")

        with open(config_path, "r", encoding='utf-8') as file:
            config_dict = ordered_yaml_load(file, yaml_loader=yaml.FullLoader)

        self._config = self._dict_to_config(config_dict)

    def _dict_to_config(self, config_dict):
        config = DictConfig()

        for key, value in config_dict.items():
            if isinstance(value, dict):
                setattr(config, key, self._dict_to_config(value))
            else:
                setattr(config, key, value)

        return config

    def __getattr__(self, name):
        return getattr(self._config, name)
