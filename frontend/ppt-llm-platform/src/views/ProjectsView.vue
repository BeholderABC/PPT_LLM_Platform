<template>
  <div class="projects-container">
    <div class="projects-header">
      <h2>我的项目</h2>
      <el-button type="primary" @click="$router.push('/generate')">
        <el-icon><Plus /></el-icon>
        新建项目
      </el-button>
    </div>

    <div class="projects-grid">
      <el-row :gutter="20">
        <el-col
          v-for="project in projectsStore.projects"
          :key="project.id"
          :xs="24"
          :sm="12"
          :md="12"
          :lg="6"
        >
          <el-card
            class="project-card"
            :body-style="{ padding: '20px' }"
            shadow="hover"
          >
            <div class="project-header">
              <h3>{{ project.title }}</h3>
              <el-dropdown trigger="click">
                <el-icon class="more-icon"><MoreFilled /></el-icon>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item @click="editProject(project)">
                      <el-icon><Edit /></el-icon>
                      编辑
                    </el-dropdown-item>
                    <el-dropdown-item @click="duplicateProject(project)">
                      <el-icon><CopyDocument /></el-icon>
                      复制
                    </el-dropdown-item>
                    <el-dropdown-item divided @click="deleteProject(project)">
                      <el-icon><Delete /></el-icon>
                      删除
                    </el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>

            <p class="project-description">{{ project.description }}</p>

            <div class="project-meta">
              <div class="meta-item">
                <el-icon><Calendar /></el-icon>
                <span>{{ formatDate(project.created_at) }}</span>
              </div>
              <div class="meta-item">
                <el-icon><Document /></el-icon>
                <span>{{ project.slide_count }} 页</span>
              </div>
            </div>

            <div class="project-actions">
              <el-button
                type="primary"
                size="small"
                @click="openProject(project)"
                class="action-button"
              >
                打开项目
              </el-button>
              <el-button
                size="small"
                @click="exportProject(project)"
                class="action-button"
              >
                导出
              </el-button>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <div v-if="projectsStore.projects.length === 0 && !projectsStore.loading" class="empty-state">
      <el-empty description="暂无项目">
        <el-button type="primary" @click="$router.push('/generate')">
          创建第一个项目
        </el-button>
      </el-empty>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useProjectsStore } from '@/stores/projects'
import type { Project } from '@/services/api'
import { ElMessageBox } from 'element-plus'

const router = useRouter()
const projectsStore = useProjectsStore()

onMounted(() => {
  // 从后端API获取项目列表
  projectsStore.fetchProjects()
})

const formatDate = (dateString: string) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN')
}

const openProject = (project: Project) => {
  router.push(`/project/${project.id}`)
}

const editProject = (project: Project) => {
  console.log('编辑项目:', project)
  // TODO: 实现编辑功能
}

const duplicateProject = async (project: Project) => {
  try {
    await ElMessageBox.confirm(
      `确定要复制项目"${project.title}"吗？`,
      '复制项目',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'info'
      }
    )
    
    const newProject = {
      title: `${project.title} (副本)`,
      description: project.description,
      status: 'draft' as const
    }
    
    await projectsStore.createProject(newProject)
  } catch  {
    // 用户取消操作
  }
}

const deleteProject = async (project: Project) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除项目"${project.title}"吗？此操作不可恢复。`,
      '删除项目',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await projectsStore.deleteProject(project.id)
  } catch  {
    // 用户取消操作
  }
}

const exportProject = (project: Project) => {
  console.log('导出项目:', project)
  // TODO: 实现导出功能
}
</script>

<style scoped>
.projects-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.projects-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.projects-header h2 {
  margin: 0;
  color: #303133;
}

.projects-grid {
  margin-bottom: 40px;
}

.project-card {
  margin-bottom: 20px;
  cursor: pointer;
  transition: transform 0.2s;
}

.project-card:hover {
  transform: translateY(-2px);
}

.project-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.project-header h3 {
  margin: 0;
  font-size: 16px;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.more-icon {
  cursor: pointer;
  color: #909399;
  font-size: 16px;
}

.more-icon:hover {
  color: #409eff;
}

.project-description {
  color: #606266;
  font-size: 14px;
  line-height: 1.5;
  margin: 10px 0;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.project-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 15px 0;
  font-size: 12px;
  color: #909399;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 5px;
}

.project-actions {
  display: flex;
  gap: 10px;
}

.action-button {
  flex: 1;
}

.empty-state {
  text-align: center;
  padding: 60px 0;
}
</style>