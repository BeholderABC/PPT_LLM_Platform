<template>
  <div class="generate-container">
    <el-card class="generate-card">
      <template #header>
        <div class="card-header">
          <h2>生成PPT大纲</h2>
          <p class="subtitle">输入您的主题或上传文档，AI将为您生成专业的PPT大纲</p>
        </div>
      </template>

      <el-form
        ref="generateFormRef"
        :model="generateForm"
        :rules="generateRules"
        label-width="120px"
        class="generate-form"
      >
        <el-form-item label="项目名称" prop="title">
          <el-input
            v-model="generateForm.title"
            placeholder="请输入项目名称"
            maxlength="50"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="输入方式" prop="inputType">
          <el-radio-group v-model="generateForm.inputType">
            <el-radio label="text">文本输入</el-radio>
            <el-radio label="file">文件上传</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item
          v-if="generateForm.inputType === 'text'"
          label="主题内容"
          prop="content"
        >
          <el-input
            v-model="generateForm.content"
            type="textarea"
            :rows="8"
            placeholder="请输入您的主题内容，可以包括背景、要点、期望的结构等详细信息..."
            maxlength="2000"
            show-word-limit
          />
        </el-form-item>

        <el-form-item
          v-if="generateForm.inputType === 'file'"
          label="上传文件"
          prop="file"
        >
          <el-upload
            ref="uploadRef"
            class="upload-area"
            drag
            accept=".txt,.pdf,.docx"
            :limit="1"
            :on-change="handleFileChange"
            :auto-upload="false"
          >
            <el-icon class="upload-icon"><Upload /></el-icon>
            <div class="upload-text">
              <div class="upload-main">拖拽文件到此处或 <em>点击上传</em></div>
              <div class="upload-sub">支持 TXT、PDF、DOCX 格式</div>
            </div>
          </el-upload>
        </el-form-item>

        <el-form-item label="大纲风格" prop="style">
          <el-select v-model="generateForm.style" placeholder="请选择大纲风格">
            <el-option label="学术风格" value="academic" />
            <el-option label="商务风格" value="business" />
            <el-option label="技术风格" value="technical" />
            <el-option label="创意风格" value="creative" />
          </el-select>
        </el-form-item>

        <el-form-item label="页数范围" prop="pageRange">
          <el-slider
            v-model="generateForm.pageRange"
            range
            :min="5"
            :max="30"
            show-stops
            show-input
            :format-tooltip="formatPageTooltip"
          />
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            @click="handleGenerate"
            :loading="loading"
            size="large"
            class="generate-button"
          >
            <el-icon><MagicStick /></el-icon>
            生成大纲
          </el-button>
          <el-button @click="handleReset" size="large">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 生成结果展示 -->
    <el-card v-if="generatedOutline" class="result-card">
      <template #header>
        <div class="result-header">
          <h3>生成的大纲</h3>
              <div class="result-actions">
            <el-button @click="editOutline" size="small">
              <el-icon><Edit /></el-icon>
              编辑
            </el-button>
            <el-popover placement="bottom" :width="260" trigger="click">
              <template #reference>
                <el-button 
                  type="success" 
                  :loading="generatingPPTX"
                  size="small"
                >
                  <el-icon><Download /></el-icon>
                  生成PPT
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
            <el-button type="primary" @click="saveProject" size="small">
              <el-icon><DocumentChecked /></el-icon>
              保存项目
            </el-button>
          </div>
        </div>
      </template>

      <div class="outline-content">
        <div v-for="(section, sectionIndex) in generatedOutline.sections" :key="sectionIndex" class="outline-section">
          <h4 class="section-title">{{ section.title }}</h4>
          <div v-for="(slide, slideIndex) in section.slides" :key="slideIndex" class="outline-slide">
            <h5 class="slide-title">{{ slide.title }}</h5>
            <ul class="slide-content">
              <li v-for="(point, pointIndex) in slide.content" :key="pointIndex">
                {{ point }}
              </li>
            </ul>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import type { FormInstance, FormRules } from 'element-plus'
import type { UploadFile } from 'element-plus'
import { aiAPI } from '@/services/api'
import { useProjectsStore } from '@/stores/projects'
import { ElMessage } from 'element-plus'

interface Slide {
  title: string
  content: string[]
}

interface Section {
  title: string
  slides: Slide[]
}

interface Outline {
  title: string
  sections: Section[]
}

const router = useRouter()
const projectsStore = useProjectsStore()
const generateFormRef = ref<FormInstance>()
const uploadRef = ref()
const loading = ref(false)
const generatingPPTX = ref(false)
const pptxTheme = ref('business')
const pptxIncludeImages = ref(false)

const generateForm = reactive({
  title: '',
  inputType: 'text',
  content: '',
  file: null as File | null,
  style: 'business',
  pageRange: [10, 20]
})

const generateRules: FormRules = {
  title: [
    { required: true, message: '请输入项目名称', trigger: 'blur' },
    { min: 2, max: 50, message: '项目名称长度在 2 到 50 个字符', trigger: 'blur' }
  ],
  content: [
    { required: true, message: '请输入主题内容', trigger: 'blur' },
    { min: 10, max: 2000, message: '主题内容长度在 10 到 2000 个字符', trigger: 'blur' }
  ],
  style: [
    { required: true, message: '请选择大纲风格', trigger: 'change' }
  ]
}

const generatedOutline = ref<Outline | null>(null)

const handleFileChange = (file: UploadFile) => {
  generateForm.file = file.raw || null
}

const formatPageTooltip = (val: number) => {
  return `${val} 页`
}

const handleGenerate = async () => {
  if (!generateFormRef.value) return
  
  await generateFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        // 处理文件上传
        let content = generateForm.content
        if (generateForm.inputType === 'file' && generateForm.file) {
          const uploadResponse = await aiAPI.uploadFile(generateForm.file)
          content = uploadResponse.data.data?.content || ''
        }
        
        // 调用后端API生成大纲
        console.log('🚀 开始生成大纲...')
        const startTime = Date.now()
        
        const response = await aiAPI.generateOutline({
          content: content,
          style: generateForm.style,
          page_range: generateForm.pageRange as [number, number]
        })
        
        const endTime = Date.now()
        console.log(`✅ 大纲生成完成，耗时: ${(endTime - startTime) / 1000}秒`)
        console.log('📋 生成的大纲数据:', response.data)
        
        // 检查响应数据结构 - 调试用
        console.log('🔍 完整响应结构检查:')
        console.log('response:', response)
        console.log('response.data:', response.data)
        console.log('response.data类型:', typeof response.data)
        
        // 尝试多种可能的数据访问路径
        let outlineData = null
        
        
        // 路径2: response.data.outline (直接响应)
        
        outlineData = response.data.outline
        console.log('获取到大纲:', outlineData)
        
        
        
        if (outlineData) {
          console.log('🔍 设置generatedOutline:', outlineData)
          generatedOutline.value = outlineData
          console.log('✅ generatedOutline已设置:', generatedOutline.value)
          console.log('🎯 第二个卡片应该显示，v-if条件:', !!generatedOutline.value)
          
          ElMessage.success(`大纲生成成功！耗时 ${((endTime - startTime) / 1000).toFixed(1)} 秒`)
          ElMessage.success('大纲已生成，请点击"保存项目"按钮保存到您的项目中')
        } else {
          console.log('❌ 无法获取大纲数据，响应结构:', response.data)
          ElMessage.error('无法解析生成的大纲数据')
        }
      } catch (error) {
        console.error('生成失败:', error)
        ElMessage.error('生成大纲失败，请重试')
      } finally {
        loading.value = false
      }
    }
  })
}

const handleReset = () => {
  generateFormRef.value?.resetFields()
  generatedOutline.value = null
}

const editOutline = () => {
  console.log('编辑大纲:', generatedOutline.value)
  // TODO: 实现大纲编辑功能
}

const generatePPTX = async () => {
  if (!generatedOutline.value) return

  generatingPPTX.value = true
  try {
    console.log('🎨 开始生成PPTX...')
    const startTime = Date.now()

    const response = await aiAPI.generatePPTX({
      outline: generatedOutline.value,
      theme: pptxTheme.value,
      include_images: pptxIncludeImages.value,
      image_provider: 'nanobanana'
    })

    const endTime = Date.now()
    console.log(`✅ PPTX生成完成，耗时: ${(endTime - startTime) / 1000}秒`)

    // Backend returns binary blob directly – no base64 decoding needed
    const blob = response.data
    const headers = response.headers
    const slideCount = headers['x-slide-count'] || '?'
    const includeImages = headers['x-include-images'] === 'true'

    // Get filename from Content-Disposition or fallback
    const disposition = headers['content-disposition'] || ''
    const filenameMatch = disposition.match(/filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/)
    const filename = filenameMatch
      ? filenameMatch[1].replace(/['"]/g, '')
      : `presentation_${Date.now()}.pptx`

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

const saveProject = async () => {
  if (!generatedOutline.value) return
  
  try {
    console.log('📝 开始保存项目...')
    console.log('项目标题:', generateForm.title)
    console.log('大纲数据:', generatedOutline.value)
    
    const projectData = {
      title: generateForm.title,
      description: `基于"${generateForm.content.substring(0, 50)}..."生成的PPT大纲`,
      outline_data: generatedOutline.value,
      status: 'draft' as const
    }
    
    console.log('📤 发送项目数据到API:', projectData)
    const newProject = await projectsStore.createProject(projectData)
    console.log("API返回", newProject)
    if (newProject) {
      console.log('✅ 项目创建成功:', newProject)
      ElMessage.success('项目保存成功！')
      console.log('🔄 跳转到项目列表页面...')
      router.push('/projects')
    } else {
      throw new Error('项目创建返回null')
    }
  } catch (error) {
    console.error('❌ 保存项目失败:', error)
    ElMessage.error('保存项目失败，请重试')
  }
}
</script>

<style scoped>
.generate-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 40px;
}

.generate-card {
  margin-bottom: 20px;
}

.card-header {
  text-align: center;
}

.card-header h2 {
  margin: 0 0 10px 0;
  color: #303133;
}

.subtitle {
  margin: 0;
  color: #909399;
  font-size: 14px;
}

.generate-form {
  padding: 20px 0;
}

.upload-area {
  width: 100%;
}

.upload-icon {
  font-size: 48px;
  color: #409eff;
  margin-bottom: 10px;
}

.upload-text {
  text-align: center;
}

.upload-main {
  font-size: 16px;
  color: #606266;
  margin-bottom: 5px;
}

.upload-main em {
  color: #409eff;
  font-style: normal;
}

.upload-sub {
  font-size: 12px;
  color: #909399;
}

.generate-button {
  min-width: 120px;
}

.result-card {
  margin-top: 20px;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.result-header h3 {
  margin: 0;
  color: #303133;
}

.outline-content {
  max-height: 600px;
  overflow-y: auto;
}

.outline-section {
  margin-bottom: 25px;
  padding: 15px;
  background-color: #f5f7fa;
  border-radius: 4px;
}

.section-title {
  margin: 0 0 15px 0;
  color: #303133;
  font-size: 18px;
}

.outline-slide {
  margin-bottom: 15px;
  padding: 10px;
  background-color: #fff;
  border-radius: 4px;
  border-left: 3px solid #409eff;
}

.slide-title {
  margin: 0 0 10px 0;
  color: #606266;
  font-size: 16px;
}

.slide-content {
  margin: 0;
  padding-left: 20px;
  color: #909399;
  font-size: 14px;
}

.slide-content li {
  margin-bottom: 5px;
}
</style>