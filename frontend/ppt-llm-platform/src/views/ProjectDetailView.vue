<template>
  <div class="project-detail-container">
    <div class="project-header">
      <div class="header-left">
        <el-button @click="$router.push('/projects')" :icon="ArrowLeft" circle />
        <h1>{{ project?.title || '加载中...' }}</h1>
      </div>
      <div class="header-actions">
        <el-button @click="editProject" :icon="Edit">编辑</el-button>
        <el-popover placement="bottom" :width="260" trigger="click">
          <template #reference>
            <el-button type="success" :loading="generatingPPTX" :icon="Download">
              {{ generatingPPTX ? '生成中...' : '生成PPT' }}
            </el-button>
          </template>
          <div class="pptx-options">
            <el-checkbox v-model="pptxIncludeImages" label="AI配图"
              size="small" />
            <div v-if="pptxIncludeImages" class="pptx-warning">
              ⏱ 启用后将调用 NanoBanana 生成每页配图，可能需要较长时间
            </div>
            <el-button type="primary" size="small" @click="generatePPTX" style="margin-top:8px;width:100%">
              确认生成
            </el-button>
          </div>
        </el-popover>
        <el-button @click="exportProject" :icon="Download">导出</el-button>
        <el-button type="primary" @click="presentProject" :icon="VideoPlay">演示</el-button>
      </div>
    </div>

    <div class="project-content">
      <el-card class="outline-card">
        <template #header>
          <div class="outline-header">
            <h3>PPT大纲</h3>
            <el-tag :type="project?.status === 'completed' ? 'success' : 'warning'">
              {{ project?.status === 'completed' ? '已完成' : '草稿' }}
            </el-tag>
          </div>
        </template>

        <div class="outline-content">
          <div
          v-for="(section, sectionIndex) in project?.outline_data?.sections || []"
            :key="sectionIndex"
            class="outline-section"
          >
            <div class="section-header">
              <h4 class="section-title">{{ section.title }}</h4>
              <el-button
                text
                size="small"
                @click="toggleSection(sectionIndex)"
                :icon="expandedSections.has(sectionIndex) ? ArrowUp : ArrowDown"
              >
                {{ expandedSections.has(sectionIndex) ? '收起' : '展开' }}
              </el-button>
            </div>

            <el-collapse-transition>
              <div v-show="expandedSections.has(sectionIndex)" class="section-slides">
                <div
                  v-for="(slide, slideIndex) in section?.slides || []"
                  :key="slideIndex"
                  class="slide-item"
                  @click="selectSlide(sectionIndex, slideIndex)"
                  :class="{ active: selectedSlide?.sectionIndex === sectionIndex && selectedSlide?.slideIndex === slideIndex }"
                >
                  <div class="slide-number">{{ sectionIndex + 1 }}.{{ slideIndex + 1 }}</div>
                  <div class="slide-content">
                    <h5 class="slide-title">{{ slide.title }}</h5>
                    <ul class="slide-points">
                      <li v-for="(point, pointIndex) in slide.content" :key="pointIndex">
                        {{ point }}
                      </li>
                    </ul>
                  </div>
                  <div class="slide-actions">
                    <el-button
                      text
                      size="small"
                      @click.stop="editSlide(sectionIndex, slideIndex)"
                      :icon="Edit"
                    />
                  </div>
                </div>
              </div>
            </el-collapse-transition>
          </div>
        </div>
      </el-card>

      <div v-if="selectedSlide" class="slide-editor">
        <el-card>
          <template #header>
            <h4>编辑幻灯片</h4>
          </template>
          
          <el-form label-width="80px">
            <el-form-item label="标题">
              <el-input
                v-model="selectedSlideData.title"
                placeholder="请输入幻灯片标题"
              />
            </el-form-item>
            
            <el-form-item label="内容要点">
              <div
                v-for="(point, index) in selectedSlideData.content"
                :key="index"
                class="point-item"
              >
                <el-input
                  v-model="selectedSlideData.content[index]"
                  placeholder="请输入要点内容"
                  class="point-input"
                >
                  <template #append>
                    <el-button
                      @click="removePoint(index)"
                      :icon="Delete"
                      :disabled="selectedSlideData.content.length <= 1"
                    />
                  </template>
                </el-input>
              </div>
              
              <el-button
                @click="addPoint"
                :icon="Plus"
                text
                type="primary"
              >
                添加要点
              </el-button>
            </el-form-item>
            
            <el-form-item>
              <el-button type="primary" @click="saveSlide">保存</el-button>
              <el-button @click="cancelEdit">取消</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import {
  ArrowLeft,
  Edit,
  Download,
  VideoPlay,
  ArrowUp,
  ArrowDown,
  Plus,
  Delete
} from '@element-plus/icons-vue'
import { useProjectsStore } from '@/stores/projects'
import { aiAPI } from '@/services/api'
import type { ProjectDetail } from '@/services/api'
import { ElMessage, ElMessageBox } from 'element-plus'

const route = useRoute()
const projectsStore = useProjectsStore()
const expandedSections = ref<Set<number>>(new Set([0]))
const selectedSlide = ref<{ sectionIndex: number; slideIndex: number } | null>(null)
const selectedSlideData = reactive({
  title: '',
  content: [] as string[]
})

// 项目数据
const project = ref<ProjectDetail | null>(null)
const generatingPPTX = ref(false)
const pptxIncludeImages = ref(false)

onMounted(async () => {
  // 从后端API获取项目详情
  const projectId = Number(route.params.id)
  if (projectId) {
    const projectData = await projectsStore.fetchProject(projectId)
    if (projectData) {
      project.value = projectData
    } else {
      // 处理获取失败的情况，可以重定向或显示错误信息
      console.error('Failed to fetch project data')
    }
  }
})

const toggleSection = (sectionIndex: number) => {
  if (expandedSections.value.has(sectionIndex)) {
    expandedSections.value.delete(sectionIndex)
  } else {
    expandedSections.value.add(sectionIndex)
  }
}

const selectSlide = (sectionIndex: number, slideIndex: number) => {
  selectedSlide.value = { sectionIndex, slideIndex }
  const sections = project.value?.outline_data?.sections || []
  const section = sections[sectionIndex]
  if (section && section.slides && section.slides[slideIndex]) {
    const slide = section.slides[slideIndex]
    selectedSlideData.title = slide.title
    selectedSlideData.content = [...slide.content]
  }
}

const editSlide = (sectionIndex: number, slideIndex: number) => {
  selectSlide(sectionIndex, slideIndex)
}

const addPoint = () => {
  selectedSlideData.content.push('')
}

const removePoint = (index: number) => {
  selectedSlideData.content.splice(index, 1)
}

const saveSlide = async () => {
  if (selectedSlide.value && project.value && project.value.outline_data) {
    const { sectionIndex, slideIndex } = selectedSlide.value
    const sections = project.value.outline_data.sections || []
    const section = sections[sectionIndex]
    if (section && section.slides && section.slides[slideIndex]) {
      section.slides[slideIndex].title = selectedSlideData.title
      section.slides[slideIndex].content = selectedSlideData.content.filter(point => point.trim())
      
      // 更新项目到后端
      try {
        await projectsStore.updateProject(project.value.id, {
          outline_data: project.value.outline_data
        })
        ElMessage.success('幻灯片保存成功！')
      } catch (error) {
        console.error('保存幻灯片失败:', error)
        ElMessage.error('保存幻灯片失败')
      }
    }
  }
}

const cancelEdit = () => {
  selectedSlide.value = null
  selectedSlideData.title = ''
  selectedSlideData.content = []
}

const editProject = () => {
  if (!project.value) return
  console.log('编辑项目:', project.value)
  
  // 进入编辑模式 - 可以编辑项目基本信息
  ElMessage.info('进入项目编辑模式')
  
  // 创建一个简单的编辑对话框
  const editDialog = ElMessageBox.prompt(
    '请输入新的项目名称',
    '编辑项目',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      inputValue: project.value.title,
      inputPattern: /^.{2,50}$/,
      inputErrorMessage: '项目名称长度必须在2-50个字符之间'
    }
  )
  
  editDialog.then(async ({ value }) => {
    if (value && value !== project.value?.title) {
      try {
        await projectsStore.updateProject(project.value.id, {
          title: value
        })
        // 更新本地显示
        if (project.value) {
          project.value.title = value
        }
        ElMessage.success('项目名称已更新')
      } catch (error) {
        console.error('更新项目失败:', error)
        ElMessage.error('更新项目失败')
      }
    }
  }).catch(() => {
    // 用户取消编辑
  })
}

const exportProject = () => {
  if (!project.value) return
  console.log('导出项目:', project.value)
  
  // 导出为Markdown格式
  try {
    const markdown = generateMarkdown(project.value)
    downloadFile(markdown, `${project.value.title}.md`, 'text/markdown')
    ElMessage.success('项目已导出为Markdown格式')
  } catch (error) {
    console.error('导出失败:', error)
    ElMessage.error('导出失败')
  }
}

const generatePPTX = async () => {
  if (!project.value?.outline_data || !project.value?.outline_data?.sections?.length) {
    ElMessage.warning('项目没有大纲数据，无法生成PPT')
    return
  }

  generatingPPTX.value = true
  try {
    console.log('🎨 开始生成PPTX...')
    const startTime = Date.now()

    const response = await aiAPI.generatePPTX({
      outline: project.value.outline_data,
      theme: 'business',
      include_images: pptxIncludeImages.value,
      image_provider: 'nanobanana'
    })

    const endTime = Date.now()
    console.log(`✅ PPTX生成完成，耗时: ${(endTime - startTime) / 1000}秒`)

    // Backend returns binary blob directly
    const blob = response.data
    const headers = response.headers
    const slideCount = headers['x-slide-count'] || '?'
    const includeImages = headers['x-include-images'] === 'true'

    const disposition = headers['content-disposition'] || ''
    const filenameMatch = disposition.match(/filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/)
    const filename = filenameMatch
      ? filenameMatch[1].replace(/['"]/g, '')
      : `${project.value?.title || 'presentation'}.pptx`

    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = filename
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    URL.revokeObjectURL(url)

    ElMessage.success(
      `PPT下载成功！共 ${slideCount} 页幻灯片` +
      (includeImages ? '（含AI生成配图）' : '')
    )
  } catch (error) {
    console.error('❌ PPT生成失败:', error)
    ElMessage.error('生成PPT失败，请重试')
  } finally {
    generatingPPTX.value = false
  }
}

const presentProject = () => {
  if (!project.value) return
  console.log('演示项目:', project.value)
  
  // 进入演示模式
  ElMessage.success('进入演示模式')
  
  // 打开新窗口进行演示
  const presentationWindow = window.open(
    `/present/${project.value.id}`,
    '_blank',
    'width=1200,height=800,menubar=no,toolbar=no,location=no,status=no'
  )
  
  if (presentationWindow) {
    // 在新窗口中加载演示内容
    presentationWindow.onload = () => {
      // 可以在这里传递项目数据给新窗口
      presentationWindow.postMessage({
        type: 'PROJECT_DATA',
        data: project.value
      }, '*')
    }
  }
}

// 生成Markdown格式的项目内容
const generateMarkdown = (projectData: ProjectDetail): string => {
  let markdown = `# ${projectData.title}\n\n`
  
  if (projectData.description) {
    markdown += `## 项目描述\n\n${projectData.description}\n\n`
  }
  
  markdown += `## PPT大纲\n\n`
  
  if (projectData.outline_data?.sections) {
    projectData.outline_data.sections.forEach((section, sectionIndex) => {
      markdown += `### ${sectionIndex + 1}. ${section.title}\n\n`
      
      if (section.slides) {
        section.slides.forEach((slide, slideIndex) => {
          markdown += `#### ${sectionIndex + 1}.${slideIndex + 1} ${slide.title}\n\n`
          
          if (slide.content && slide.content.length > 0) {
            slide.content.forEach(point => {
              markdown += `- ${point}\n`
            })
            markdown += '\n'
          }
        })
      }
    })
  }
  
  markdown += `\n---\n*生成时间: ${new Date().toLocaleString()}*\n`
  return markdown
}

// 下载文件辅助函数
const downloadFile = (content: string, filename: string, mimeType: string) => {
  const blob = new Blob([content], { type: mimeType })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
}
</script>

<style scoped>
.project-detail-container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 30px 20px;
}

.project-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 1px solid #e4e7ed;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 20px;
}

.header-left h1 {
  margin: 0;
  color: #303133;
  font-size: 28px;
  font-weight: 600;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.header-actions .el-button {
  min-width: 100px;
}

.project-content {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 30px;
}

.outline-card {
  height: fit-content;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.outline-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
}

.outline-header h3 {
  margin: 0;
  color: #303133;
  font-size: 20px;
}

.outline-content {
  max-height: 70vh;
  overflow-y: auto;
  padding: 0 20px 20px;
}

.outline-section {
  margin-bottom: 25px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  overflow: hidden;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background-color: #f5f7fa;
  border-bottom: 1px solid #e4e7ed;
}

.section-title {
  margin: 0;
  color: #303133;
  font-size: 18px;
  font-weight: 500;
}

.section-slides {
  padding: 15px;
}

.slide-item {
  display: flex;
  align-items: flex-start;
  gap: 20px;
  padding: 20px;
  margin-bottom: 15px;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.3s;
  background-color: #fff;
}

.slide-item:hover {
  background-color: #f5f7fa;
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.slide-item.active {
  background-color: #ecf5ff;
  border-color: #409eff;
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.2);
}

.slide-number {
  flex-shrink: 0;
  width: 50px;
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #409eff;
  color: white;
  border-radius: 50%;
  font-weight: bold;
  font-size: 16px;
}

.slide-content {
  flex: 1;
  min-width: 0;
}

.slide-title {
  margin: 0 0 12px 0;
  color: #303133;
  font-size: 16px;
  font-weight: 500;
  line-height: 1.4;
}

.slide-points {
  margin: 0;
  padding-left: 20px;
  color: #606266;
  font-size: 14px;
  line-height: 1.6;
}

.slide-points li {
  margin-bottom: 6px;
}

.slide-actions {
  flex-shrink: 0;
  display: flex;
  align-items: center;
}

.slide-editor {
  height: fit-content;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.point-item {
  margin-bottom: 12px;
}

.point-input {
  width: 100%;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .project-content {
    grid-template-columns: 1fr;
    gap: 20px;
  }
  
  .project-detail-container {
    padding: 20px 15px;
  }
  
  .header-actions .el-button {
    min-width: 80px;
    font-size: 14px;
  }
}

@media (max-width: 768px) {
  .project-header {
    flex-direction: column;
    gap: 15px;
    align-items: flex-start;
  }
  
  .header-actions {
    width: 100%;
    justify-content: flex-end;
  }
  
  .slide-item {
    padding: 15px;
    gap: 15px;
  }
  
  .slide-number {
    width: 40px;
    height: 40px;
    font-size: 14px;
  }
}
</style>
