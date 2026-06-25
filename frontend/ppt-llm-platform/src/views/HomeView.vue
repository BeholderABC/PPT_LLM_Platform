<script setup lang="ts">
import { useRouter } from 'vue-router'

const router = useRouter()

const features = [
  {
    title: '智能大纲生成',
    description: '基于AI技术，自动分析您的主题内容，生成专业的PPT大纲结构',
    icon: 'MagicStick'
  },
  {
    title: '多格式支持',
    description: '支持文本输入、PDF、Word文档等多种输入方式，灵活便捷',
    icon: 'Document'
  },
  {
    title: '个性化定制',
    description: '提供多种大纲风格选择，满足不同场景和需求的演示文稿',
    icon: 'Brush'
  },
  {
    title: '项目管理',
    description: '便捷的项目管理功能，支持保存、编辑、导出等多种操作',
    icon: 'Folder'
  }
]

const startCreating = () => {
  router.push('/generate')
}

const viewProjects = () => {
  router.push('/projects')
}
</script>

<template>
  <div class="home-container">
    <!-- Hero Section -->
    <div class="hero-section">
      <div class="hero-content">
        <h1 class="hero-title">
          AI驱动的
          <span class="highlight">PPT大纲生成</span>
          平台
        </h1>
        <p class="hero-description">
          利用先进的人工智能技术，将您的想法快速转化为专业的演示文稿大纲。
          节省时间，提升效率，让您的演示更加出色。
        </p>
        <div class="hero-actions">
          <el-button type="primary" size="large" @click="startCreating">
            <el-icon><MagicStick /></el-icon>
            开始创建
          </el-button>
          <el-button size="large" @click="viewProjects">
            <el-icon><Folder /></el-icon>
            查看项目
          </el-button>
        </div>
      </div>
      <div class="hero-image">
        <img src="@/assets/logo.svg" alt="PPT LLM Platform" class="hero-logo" />
      </div>
    </div>

    <!-- Features Section -->
    <div class="features-section">
      <h2 class="section-title">核心功能</h2>
      <div class="features-grid">
        <div v-for="feature in features" :key="feature.title" class="feature-card">
          <div class="feature-icon">
            <el-icon :size="48">
              <component :is="feature.icon" />
            </el-icon>
          </div>
          <h3 class="feature-title">{{ feature.title }}</h3>
          <p class="feature-description">{{ feature.description }}</p>
        </div>
      </div>
    </div>

    <!-- How It Works Section -->
    <div class="how-it-works-section">
      <h2 class="section-title">如何使用</h2>
      <div class="steps-container">
        <div class="step-item">
          <div class="step-number">1</div>
          <div class="step-content">
            <h3>输入主题</h3>
            <p>输入您的演示主题或上传相关文档</p>
          </div>
        </div>
        <div class="step-arrow">
          <el-icon><ArrowRight /></el-icon>
        </div>
        <div class="step-item">
          <div class="step-number">2</div>
          <div class="step-content">
            <h3>选择风格</h3>
            <p>选择适合的大纲风格和页数范围</p>
          </div>
        </div>
        <div class="step-arrow">
          <el-icon><ArrowRight /></el-icon>
        </div>
        <div class="step-item">
          <div class="step-number">3</div>
          <div class="step-content">
            <h3>生成大纲</h3>
            <p>AI自动生成专业的PPT大纲</p>
          </div>
        </div>
      </div>
    </div>

    <!-- CTA Section -->
    <div class="cta-section">
      <h2 class="cta-title">准备好开始了吗？</h2>
      <p class="cta-description">立即体验AI驱动的PPT大纲生成，让您的演示更加专业</p>
      <el-button type="primary" size="large" @click="startCreating">
        免费开始使用
      </el-button>
    </div>
  </div>
</template>

<style scoped>
.home-container {
  width: 100%;
  /* max-width: 1200px; */
  /* margin: 0 auto; */
  padding: 40px 20px;
  box-sizing: border-box;
}

/* Hero Section */
.hero-section {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 60px;
  align-items: center;
  margin-bottom: 80px;
  min-height: 400px;
}

.hero-content {
  text-align: left;
}

.hero-title {
  font-size: 48px;
  font-weight: bold;
  color: #303133;
  margin: 0 0 20px 0;
  line-height: 1.2;
}

.highlight {
  color: #409eff;
}

.hero-description {
  font-size: 18px;
  color: #606266;
  line-height: 1.6;
  margin: 0 0 30px 0;
}

.hero-actions {
  display: flex;
  gap: 15px;
}

.hero-image {
  display: flex;
  justify-content: center;
  align-items: center;
}

.hero-logo {
  width: 300px;
  height: 300px;
  filter: drop-shadow(0 4px 8px rgba(0, 0, 0, 0.1));
}

/* Features Section */
.features-section {
  margin-bottom: 80px;
}

.section-title {
  text-align: center;
  font-size: 36px;
  color: #303133;
  margin: 0 0 50px 0;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 30px;
}

.feature-card {
  text-align: center;
  padding: 30px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  transition: all 0.3s;
}

.feature-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
}

.feature-icon {
  color: #409eff;
  margin-bottom: 20px;
}

.feature-title {
  font-size: 20px;
  color: #303133;
  margin: 0 0 15px 0;
}

.feature-description {
  color: #606266;
  line-height: 1.6;
  margin: 0;
}

/* How It Works Section */
.how-it-works-section {
  margin-bottom: 80px;
}

.steps-container {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 30px;
  margin-top: 50px;
}

.step-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  max-width: 200px;
}

.step-number {
  width: 60px;
  height: 60px;
  background-color: #409eff;
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  font-weight: bold;
  margin-bottom: 20px;
}

.step-content h3 {
  font-size: 18px;
  color: #303133;
  margin: 0 0 10px 0;
}

.step-content p {
  color: #606266;
  margin: 0;
  font-size: 14px;
}

.step-arrow {
  color: #409eff;
  font-size: 24px;
}

/* CTA Section */
.cta-section {
  text-align: center;
  padding: 60px 40px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  color: white;
}

.cta-title {
  font-size: 36px;
  margin: 0 0 15px 0;
}

.cta-description {
  font-size: 18px;
  margin: 0 0 30px 0;
  opacity: 0.9;
}

/* Responsive Design */
@media (max-width: 768px) {
  .hero-section {
    grid-template-columns: 1fr;
    text-align: center;
  }
  
  .hero-title {
    font-size: 36px;
  }
  
  .steps-container {
    flex-direction: column;
  }
  
  .step-arrow {
    transform: rotate(90deg);
  }
}
</style>
