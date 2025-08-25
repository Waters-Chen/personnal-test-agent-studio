// API框架使用示例

import React from 'react'
import { useWorkflows, useCreateWorkflow, useLogin } from './index'

// 工作流列表组件示例
export function WorkflowListExample() {
  const workflows = useWorkflows()
  const createWorkflow = useCreateWorkflow()

  const handleCreate = async () => {
    try {
      await createWorkflow.mutateAsync({
        name: '新工作流',
        description: '这是一个新的工作流',
        trigger: 'manual',
        workflowData: { nodes: [], edges: [] }
      })
    } catch (error) {
      console.error('创建工作流失败:', error)
    }
  }

  if (workflows.isLoading) return <div>加载中...</div>
  if (workflows.error) return <div>加载失败: {workflows.error.message}</div>

  return (
    <div>
      <button onClick={handleCreate}>创建工作流</button>
      {workflows.data?.data?.items?.map(workflow => (
        <div key={workflow.id}>
          <h3>{workflow.name}</h3>
          <p>{workflow.description}</p>
          <span>状态: {workflow.status}</span>
        </div>
      ))}
    </div>
  )
}

// 登录组件示例
export function LoginExample() {
  const login = useLogin()

  const handleLogin = async () => {
    try {
      await login.mutateAsync({
        username: 'user@example.com',
        password: 'password123'
      })
    } catch (error) {
      console.error('登录失败:', error)
    }
  }

  return (
    <div>
      <button onClick={handleLogin} disabled={login.isLoading}>
        {login.isLoading ? '登录中...' : '登录'}
      </button>
    </div>
  )
}
