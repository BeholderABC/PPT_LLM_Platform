<template>
  <div class="debug-test">
    <h2>🔍 浏览器请求调试测试</h2>
    
    <div class="test-section">
      <h3>1. 用户登录</h3>
      <button @click="testLogin" :disabled="loading">测试登录</button>
      <div v-if="loginResult" class="result">
        <h4>登录结果:</h4>
        <pre>{{ JSON.stringify(loginResult, null, 2) }}</pre>
      </div>
    </div>

    <div class="test-section">
      <h3>2. 获取项目列表</h3>
      <button @click="testGetProjects" :disabled="loading">测试获取项目列表</button>
      <div v-if="projectsResult" class="result">
        <h4>项目列表结果:</h4>
        <pre>{{ JSON.stringify(projectsResult, null, 2) }}</pre>
      </div>
    </div>

    <div class="test-section">
      <h3>3. 生成大纲</h3>
      <button @click="testGenerateOutline" :disabled="loading">测试生成大纲</button>
      <div v-if="outlineResult" class="result">
        <h4>生成大纲结果:</h4>
        <pre>{{ JSON.stringify(outlineResult, null, 2) }}</pre>
      </div>
    </div>

    <div class="test-section">
      <h3>4. 请求对比分析</h3>
      <button @click="compareRequests" :disabled="loading">对比请求差异</button>
      <div v-if="comparisonResult" class="result">
        <h4>请求对比结果:</h4>
        <pre>{{ comparisonResult }}</pre>
      </div>
    </div>

    <div class="test-section">
      <h3>5. 测试Accept头影响</h3>
      <button @click="testAcceptHeader">测试Accept头是否导致422</button>
      <div v-if="acceptResult" class="result">
        <h4>Accept头测试结果:</h4>
        <pre>{{ acceptResult }}</pre>
      </div>
    </div>

    <div class="test-section">
      <h3>6. 清除日志</h3>
      <button @click="clearLogs">清除请求日志</button>
    </div>

    <div v-if="loading" class="loading">
      测试中...
    </div>

    <div v-if="error" class="error">
      <h4>错误:</h4>
      <pre>{{ error }}</pre>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { authAPI, projectAPI, aiAPI } from '@/services/api'
import { requestAnalyzer } from '@/services/request-analyzer'
import { directAPITester } from '@/services/direct-api-tester'

const loading = ref(false)
const error = ref('')
const token = ref('')
const loginResult = ref<unknown>(null)
const projectsResult = ref<unknown>(null)
const outlineResult = ref<unknown>(null)
const comparisonResult = ref('')
const acceptResult = ref('')

const testLogin = async () => {
  loading.value = true
  error.value = ''
  
  try {
    const response = await authAPI.login({
      username: 'testuser',
      password: 'test123'
    })
    
    loginResult.value = response.data
    token.value = response.data.data?.access_token || ''
    
    console.log('✅ 登录成功:', response.data)
    console.log('登录响应数据:', response.data)
    console.log('access_token:', response.data.access_token)
    console.log('localStorage中的token:', localStorage.getItem('access_token'))
    
    // 检查响应格式
    if (response.data.access_token) {
      console.log('✅ 响应包含access_token')
    } else {
      console.log('❌ 响应不包含access_token，可用字段:', Object.keys(response.data))
    }
    
  } catch (err: unknown) {
    const errorObj = err as { response?: { data?: { error?: string } }; message?: string }
    error.value = `登录失败: ${errorObj.response?.data?.error || errorObj.message || '未知错误'}`
    console.error('❌ 登录失败:', err)
  } finally {
    loading.value = false
  }
}

const testGetProjects = async () => {
  loading.value = true
  error.value = ''
  
  try {
    const response = await projectAPI.getProjects()
    projectsResult.value = response.data
    
    console.log('✅ 获取项目列表成功:', response.data)
  } catch (err: unknown) {
    const errorObj = err as { response?: { data?: { error?: string }; status?: number } }
    error.value = `获取项目列表失败: ${errorObj.response?.data?.error || '未知错误'}`
    console.error('❌ 获取项目列表失败:', err)
    
    if (errorObj.response?.status === 422) {
      console.error('🔍 422错误详情:', errorObj.response.data)
    }
  } finally {
    loading.value = false
  }
}

const testGenerateOutline = async () => {
  loading.value = true
  error.value = ''
  
  try {
    const response = await aiAPI.generateOutline({
      content: '测试内容：人工智能的发展历程',
      style: 'academic'
    })
    outlineResult.value = response.data
    
    console.log('✅ 生成大纲成功:', response.data)
  } catch (err: unknown) {
    const errorObj = err as { response?: { data?: { error?: string }; status?: number } }
    error.value = `生成大纲失败: ${errorObj.response?.data?.error || '未知错误'}`
    console.error('❌ 生成大纲失败:', err)
    
    if (errorObj.response?.status === 422) {
      console.error('🔍 422错误详情:', errorObj.response.data)
    }
  } finally {
    loading.value = false
  }
}

const compareRequests = async () => {
  loading.value = true
  error.value = ''
  
  try {
    // 运行直接API测试
    await directAPITester.runComparisonTest()
    
    // 对比请求
    requestAnalyzer.compareRequests('/projects')
    requestAnalyzer.compareRequests('/generate-outline')
    
    const allRequests = requestAnalyzer.export()
    const browserRequests = allRequests.filter(r => r.source === 'browser')
    const directRequests = allRequests.filter(r => r.source === 'direct')
    
    comparisonResult.value = `
浏览器请求数量: ${browserRequests.length}
直接API请求数量: ${directRequests.length}

最新浏览器请求:
${JSON.stringify(browserRequests[browserRequests.length - 1], null, 2)}

最新直接API请求:
${JSON.stringify(directRequests[directRequests.length - 1], null, 2)}
    `.trim()
    
  } catch (err: unknown) {
    const errorObj = err as { message?: string }
    error.value = `对比失败: ${errorObj.message || '未知错误'}`
    console.error('❌ 对比失败:', err)
  } finally {
    loading.value = false
  }
}

const testAcceptHeader = async () => {
  loading.value = true
  error.value = ''
  
  try {
    // 先登录获取token
    const loginResponse = await authAPI.login({
      username: 'testuser',
      password: 'test123'
    })
    
    const token = loginResponse.data.data?.access_token || ''
    
    console.log('🔍 DebugTest获取的Token详情:')
    console.log('Token长度:', token.length)
    console.log('Token前20字符:', token.slice(0, 20))
    console.log('Token后20字符:', token.slice(-20))
    console.log('Token包含空格:', token.includes(' '))
    console.log('Token包含换行:', token.includes('\n'))
    console.log('Token类型:', typeof token)
    
    // 检查localStorage中的token
    const localStorageToken = localStorage.getItem('access_token')
    console.log('🔍 localStorage中的Token详情:')
    console.log('localStorage Token长度:', localStorageToken?.length || 'null')
    console.log('localStorage Token前20字符:', localStorageToken?.slice(0, 20) || 'null')
    console.log('localStorage Token后20字符:', localStorageToken?.slice(-20) || 'null')
    console.log('Token是否相同:', token === localStorageToken)
    
    // 使用Axios（通过api.ts）测试 - 应该使用localStorage中的token
    console.log('🔍 测试Axios请求（使用localStorage token）...')
    const axiosResponse = await projectAPI.getProjects()
    console.log('Axios请求成功:', axiosResponse.status)
    
    // 使用fetch直接测试，模拟浏览器的Accept头
    const response = await fetch('http://localhost:5000/api/projects', {
      method: 'GET',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Accept': 'application/json, text/plain, */*'  // 浏览器Accept头
      }
    })
    
    const data = await response.json()
    
    acceptResult.value = `
状态码: ${response.status}
响应数据: ${JSON.stringify(data, null, 2)}
Token长度: ${token.length}
localStorage Token长度: ${localStorageToken?.length || 'null'}
Token是否相同: ${token === localStorageToken}
Axios请求状态: ${axiosResponse.status}

对比结果：Axios使用localStorage token成功，fetch使用相同token失败？
    `.trim()
    
    console.log('🔍 Accept头测试结果:', { status: response.status, data })
    
  } catch (err: unknown) {
    const errorObj = err as { message?: string }
    error.value = `Accept头测试失败: ${errorObj.message || '未知错误'}`
    console.error('❌ Accept头测试失败:', err)
  } finally {
    loading.value = false
  }
}

const clearLogs = () => {
  requestAnalyzer.clear()
  loginResult.value = null
  projectsResult.value = null
  outlineResult.value = null
  comparisonResult.value = ''
  acceptResult.value = ''
  error.value = ''
  console.log('🗑️ 日志已清除')
}
</script>

<style scoped>
.debug-test {
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;
}

.test-section {
  margin-bottom: 30px;
  padding: 20px;
  border: 1px solid #ddd;
  border-radius: 8px;
  background-color: #f9f9f9;
}

.test-section h3 {
  margin-top: 0;
  color: #333;
}

button {
  padding: 10px 20px;
  margin-right: 10px;
  margin-bottom: 10px;
  background-color: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

button:hover:not(:disabled) {
  background-color: #0056b3;
}

button:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.result {
  margin-top: 15px;
  padding: 15px;
  background-color: #e9ecef;
  border-radius: 4px;
}

.result h4 {
  margin-top: 0;
}

pre {
  margin: 0;
  white-space: pre-wrap;
  word-break: break-all;
  font-size: 12px;
}

.loading {
  text-align: center;
  padding: 20px;
  color: #007bff;
  font-weight: bold;
}

.error {
  margin-top: 15px;
  padding: 15px;
  background-color: #f8d7da;
  color: #721c24;
  border-radius: 4px;
  border: 1px solid #f5c6cb;
}

.error h4 {
  margin-top: 0;
}
</style>
