import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Project, ProjectDetail, CreateProjectRequest } from '@/services/api'
import { projectAPI } from '@/services/api'
import { ElMessage } from 'element-plus'

export const useProjectsStore = defineStore('projects', () => {
  // State
  const projects = ref<Project[]>([])
  const currentProject = ref<ProjectDetail | null>(null)
  const loading = ref(false)

  // Actions
  const fetchProjects = async () => {
    loading.value = true
    try {
      const response = await projectAPI.getProjects()
      console.log(response)
      const data  = response.data
      console.log(data)
      if (data?.projects) {
        projects.value = data.projects
        
      }
    } catch (error) {
      console.error('Failed to fetch projects:', error)
      ElMessage.error('获取项目列表失败')
    } finally {
      loading.value = false
    }
  }

  const fetchProject = async (id: number) => {
    loading.value = true
    try {
      const response = await projectAPI.getProject(id)
      const  data  = response.data
      
      if (data?.project) {
        currentProject.value = data.project
        return data.project
      }
    } catch (error) {
      console.error('Failed to fetch project:', error)
      ElMessage.error('获取项目详情失败')
    } finally {
      loading.value = false
    }
  }

  const createProject = async (projectData: CreateProjectRequest) => {
    loading.value = true
    try {
      console.log("开始创建项目")
      const response = await projectAPI.createProject(projectData)
      console.log("创建API返回",response)
      const data = response.data
      console.log("读取到的data",data)
      
      if (data?.project) {
        projects.value.unshift(data.project)
        ElMessage.success('项目创建成功')
        return data.project
      }
    } catch (error) {
      console.log('Failed to create project:', error)
      ElMessage.error('创建项目失败')
    } finally {
      loading.value = false
    }
  }

  const updateProject = async (id: number, projectData: Partial<CreateProjectRequest>) => {
    loading.value = true
    try {
      await projectAPI.updateProject(id, projectData)
      
      // Update local projects list
      const index = projects.value.findIndex(p => p.id === id)
      if (index !== -1 && projects.value[index]) {
        projects.value[index] = { ...projects.value[index], ...projectData }
      }
      
      // Update current project if it's the one being updated
      if (currentProject.value && currentProject.value.id === id) {
        currentProject.value = { ...currentProject.value, ...projectData }
      }
      
      ElMessage.success('项目更新成功')
    } catch (error) {
      console.error('Failed to update project:', error)
      ElMessage.error('更新项目失败')
    } finally {
      loading.value = false
    }
  }

  const deleteProject = async (id: number) => {
    try {
      await projectAPI.deleteProject(id)
      
      // Remove from local projects list
      const index = projects.value.findIndex(p => p.id === id)
      if (index !== -1 && projects.value[index]) {
        projects.value.splice(index, 1)
      }
      
      // Clear current project if it's the one being deleted
      if (currentProject.value && currentProject.value.id === id) {
        currentProject.value = null
      }
      
      ElMessage.success('项目删除成功')
    } catch (error) {
      console.error('Failed to delete project:', error)
      ElMessage.error('删除项目失败')
    }
  }

  const setCurrentProject = (project: ProjectDetail | null) => {
    currentProject.value = project
  }

  const clearCurrentProject = () => {
    currentProject.value = null
  }

  return {
    // State
    projects,
    currentProject,
    loading,
    
    // Actions
    fetchProjects,
    fetchProject,
    createProject,
    updateProject,
    deleteProject,
    setCurrentProject,
    clearCurrentProject
  }
})