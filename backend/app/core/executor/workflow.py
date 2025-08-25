#!/usr/bin/env python
# -*- coding: UTF-8 -*-
# Copyright (c) Huawei Technologies Co., Ltd. 2025-2025. All rights reserved.

from app.core.common.dl import Workflow as DlWorkflow
from app.core.common.dl import LoopBody

from jiuwen.core.workflow.base import Workflow as InvokableWorkflow
from jiuwen.core.workflow.base import WorkflowConfig
from jiuwen.core.workflow.workflow_config import WorkflowMetadata
from jiuwen.graph.pregel.graph import PregelGraph
from jiuwen.core.component.start_comp import Start
from jiuwen.core.component.end_comp import End
from jiuwen.core.graph.executable import Input, Output, Executable
from jiuwen.core.context.context import Context

from app.core.executor.compile.intent_detection_comp_compiler import IntentDetectionCompCompiler
from app.core.executor.compile.llm_comp_compiler import LLMCompCompiler
from app.core.executor.compile.questioner_comp_compiler import QuestionerCompCompiler

from jiuwen.core.component.branch_comp import BranchComponent
from jiuwen.core.common.logging import logger
from jiuwen.core.component.workflow_comp import ExecWorkflowComponent
from abc import ABC, abstractmethod

from jiuwen.core.component.loop_comp import LoopComponent, LoopGroup
from jiuwen.core.component.loop_callback.intermediate_loop_var import IntermediateLoopVarCallback
from jiuwen.core.component.loop_callback.output import OutputCallback
from jiuwen.core.component.condition.array import ArrayCondition
from jiuwen.core.component.condition.number import NumberCondition
from jiuwen.core.component.base import WorkflowComponent
from typing import AsyncIterator


class IWorkflowLoader(ABC):
    @abstractmethod
    async def get_compiled_workflow(self, id: str, version: str) -> InvokableWorkflow:
        pass


class Workflow:
    def __init__(self, workflow: DlWorkflow):
        self.workflow = workflow

    async def process_components(self, flow, dl_wf_components, loader=None):
        for comp in dl_wf_components:
            if comp.id in self.workflow.start_id:
                compiled_comp = self.MockStartNode(comp.id, comp.name, comp.configs)
                flow.set_start_comp(comp.id, compiled_comp, comp.inputs)
            if comp.id in self.workflow.end_id:
                compiled_comp = self.MockEndNode(comp.id, comp.name, comp.configs)
                flow.set_end_comp(comp.id, compiled_comp, comp.inputs)
            else:
                compiled_comp = await self.compile_component(comp, loader)
                if compiled_comp is None:
                    continue
                flow.add_workflow_comp(comp.id, compiled_comp, inputs_schema=comp.inputs)
        return flow

    async def compile(self, loader: IWorkflowLoader = None):
        flow = InvokableWorkflow(WorkflowConfig(metadata=WorkflowMetadata(
            name=self.workflow.name,
            id=self.workflow.id,
            version=self.workflow.version,
        )), PregelGraph())

        flow = await self.process_components(flow, self.workflow.components, loader)
        flow = await self.process_connections(flow, self.workflow.connections)
        return flow

    async def compile_component(self, comp, loader=None):
        compiled_comp = None
        if comp.type == 'jiuwen.LLMComponent':
            llm_compiler = LLMCompCompiler(comp.configs)
            compiled_comp = llm_compiler.compile()

        if comp.type == 'jiuwen.QuestionerComponent':
            questioner_compiler = QuestionerCompCompiler(comp.configs)
            compiled_comp = questioner_compiler.compile()

        if comp.type == 'jiuwen.IntentDetectionComponent':
            compiler = IntentDetectionCompCompiler(comp.configs)
            compiled_comp = compiler.compile()

        if comp.type == 'jiuwen.switchCase':
            branch_compiler = BranchCompCompiler(comp.id, comp.branches, self.workflow.connections)
            compiled_comp = branch_compiler.compile()

        if comp.type == "WorkflowComposite":
            compiled_comp = await self._create_exec_workflow_component(comp.referenceIR, loader)

        if comp.type == "jiuwen.loop":
            compiled_comp = await self._create_loop_component(comp.id, comp.inputs, comp.configs)

        if comp.type == "PrintCompTest":
            compiled_comp = self.MockPrintNode(comp.id, comp.configs)

        return compiled_comp

    async def process_connections(self, flow, dl_wf_connections):
        for conn in dl_wf_connections:
            if conn.branchId:
                continue
            flow.add_connection(conn.source, conn.target)
        return flow

    async def _create_exec_workflow_component(self, ref_ir, loader):
        sub_id = ref_ir['id']
        sub_version = ref_ir['version']
        sub_workflow = await loader.get_compiled_workflow(sub_id, sub_version)
        return ExecWorkflowComponent(sub_workflow)

    async def _create_loop_component(self, comp_id, comp_inputs, comp_configs):
        # create loop component
        loop_group = LoopGroup(WorkflowConfig(), PregelGraph())
        loop_body = LoopBody(connections=comp_configs["loopBody"]['connections'],
                             components=comp_configs["loopBody"]['components'],
                             startId=comp_configs["loopBody"]['startId'],
                             endId=comp_configs["loopBody"]['endId'])
        loop_group.start_nodes(loop_body.start_id)
        loop_group.end_nodes(loop_body.end_id)
        loop_group = await self.process_components(loop_group, loop_body.components)
        loop_group = await self.process_connections(loop_group, loop_body.connections)

        intermediate_callback = IntermediateLoopVarCallback(comp_inputs['intermediateVar'])
        output_callback = OutputCallback(comp_inputs['outputCallback'])
        if comp_configs["loopType"] == "numLoop":
            num_condition = NumberCondition(comp_inputs['loopNum'])
            loop_comp = LoopComponent(comp_id, loop_group, PregelGraph(), num_condition,
                                      callbacks=[output_callback, intermediate_callback])
        else:
            array_condition = ArrayCondition(comp_id, arrays=comp_configs['loopArray'])
            loop_comp = LoopComponent(comp_id, loop_group, PregelGraph(), array_condition,
                                      callbacks=[output_callback, intermediate_callback])
        return loop_comp

    class MockStartNode(Start):
        def __init__(self, node_id, configs):
            super().__init__(node_id, configs)
            self.node_id = node_id

        async def invoke(self, inputs: Input, context: Context) -> Output:
            print(f"****** The invoke INPUT component id is : {self.node_id} ******")
            return inputs

    class MockEndNode(End):
        def __init__(self, node_id, node_name, configs):
            super().__init__(node_id, node_name, configs)
            self.node_id = node_id

        async def invoke(self, inputs: Input, context: Context) -> Output:
            print(f"****** The invoke OUTPUT component id is : {self.node_id} ******")
            return inputs

    class MockPrintNode(Executable, WorkflowComponent):
        def __init__(self, node_id, configs):
            super().__init__()
            self.node_id = node_id
            self.configs = configs

        async def invoke(self, inputs: Input, context: Context) -> Output:
            print(f"****** The invoke PRINT component id is : {self.node_id} ******")
            return inputs

        async def stream(self, inputs: Input, context: Context) -> AsyncIterator[Output]:
            pass

        async def collect(self, inputs: AsyncIterator[Input], context: Context) -> Output:
            pass

        async def transform(self, inputs: AsyncIterator[Input], context: Context) -> AsyncIterator[Output]:
            pass

        async def interrupt(self, message: dict):
            pass

        def to_executable(self) -> Executable:
            return self


class BranchCompCompiler():
    def __init__(self, node_id: str, branch_comp_branches: list, workflow_connections: list):
        self.component_id = node_id
        self.branch_list = branch_comp_branches
        self.workflow_connections = workflow_connections

    def compile(self):
        branch_comp = BranchComponent()
        if not self.branch_list:
            logger.error(
                f" The branches in component id: {self.component_id} is empty, please check!"
            )

        for branch_info in self.branch_list:
            if not branch_info.branch_id:
                logger.error(
                    f" The branches in component id: {self.component_id} branchid is empty, please check!"
                )

            for conn in self.workflow_connections:
                if not conn.branchId:
                    continue
                if conn.branchId == branch_info.branch_id:
                    branch_target = conn.target
                    branch_comp.add_branch(condition=branch_info.bool_expression,
                                           target=[branch_target], branch_id=branch_info.branch_id)
        return branch_comp
