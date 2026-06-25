import axios from 'axios'
import type { AxiosInstance, AxiosResponse, InternalAxiosRequestConfig } from 'axios'
import { requestAnalyzer } from './request-analyzer'

// API配置
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api'

// 创建axios实例
const api: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000,
  headers: {
    'Content-Type': 'application/json'
  },
  // 重要：确保GET请求不发送数据
  transformRequest: [(data, headers) => {
    // 如果是GET请求，不转换数据
    if (headers && headers['Content-Type'] === 'application/json' && !data) {
      return data;
    }
    return JSON.stringify(data);
  }]
})

// 请求拦截器
api.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    // 从localStorage获取token
    const token = localStorage.getItem('access_token')
    
    
    
    // 记录浏览器请求
    const requestAnalysis = {
      url: config.url || '',
      method: config.method?.toUpperCase() || 'GET',
      headers: { ...config.headers } as Record<string, string>,
      body: config.data,
      timestamp: new Date().toISOString(),
      source: 'browser' as const
    }
    
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
      requestAnalysis.headers.Authorization = `Bearer ${token}`
    }
    
    // 记录请求到分析器
    requestAnalyzer.logRequest(requestAnalysis)
    
    console.log('🌐 浏览器请求详情:', requestAnalysis)
    return config
  },
  (error) => {
    console.error('API Request Interceptor Error:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  (response: AxiosResponse) => {
    console.log('✅ API响应成功:', {
      status: response.status,
      url: response.config.url,
      method: response.config.method,
      data: response.data
    })
    return response
  },
  (error) => {
    console.error('❌ API响应错误:', {
      status: error.response?.status,
      url: error.config?.url,
      method: error.config?.method,
      error: error.response?.data,
      headers: error.response?.headers
    })
    
    if (error.response?.status === 401) {
      // Token过期或无效，清除本地存储并跳转到登录页
      localStorage.removeItem('access_token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// API响应类型
interface ApiResponse<T = unknown> {
  message?: string
  error?: string
  data?: T
}

// 用户相关接口
export interface User {
  id: number
  username: string
  email: string
}

export interface LoginRequest {
  username: string
  password: string
}

export interface RegisterRequest {
  username: string
  email: string
  password: string
}

export interface AuthResponse {
  message: string
  access_token: string
  user: User
}

// 项目相关接口
export interface Project {
  id: number
  title: string
  description?: string
  status: 'draft' | 'completed'
  created_at: string
  updated_at: string
  slide_count?: number
}

export interface ProjectDetail extends Project {
  content?: string
  outline_data?: OutlineData
}

export interface Slide {
  title: string
  content: string[]
}

export interface Section {
  title: string
  slides: Slide[]
}

export interface OutlineData {
  title: string
  sections: Section[]
}

export interface CreateProjectRequest {
  title: string
  description?: string
  content?: string
  outline_data?: OutlineData
  status?: 'draft' | 'completed'
}

export interface GenerateOutlineRequest {
  content: string
  style?: string
  page_range?: [number, number]
}

export interface GenerateOutlineResponse {
  outline: OutlineData
  style: string
  page_range: [number, number]
}

export interface PPTXGenerationRequest {
  outline: OutlineData
  theme?: string
  include_images?: boolean
  image_provider?: string
}

export interface PPTXGenerationResponse {
  message: string
  filename: string
  file_size: number
  slide_count: number
  pptx_base64: string
  include_images: boolean
  theme: string

  /** @deprecated Backend now returns binary blob; use blob response instead */
}

export interface FileUploadResponse {
  content: string
  filename: string
}

// API服务
export const authAPI = {
  // 用户注册
  register: (data: RegisterRequest): Promise<AxiosResponse<ApiResponse<AuthResponse>>> => {
    return api.post('/register', data)
  },

  // 用户登录
  login: (data: LoginRequest): Promise<AxiosResponse<ApiResponse<AuthResponse>>> => {
    return api.post('/login', data)
  }
}

export const projectAPI = {
  // 获取项目列表
  getProjects: (): Promise<AxiosResponse<ApiResponse<{ projects: Project[] }>>> => {
    return api.get('/projects')
  },

  // 获取项目详情
  getProject: (id: number): Promise<AxiosResponse<ApiResponse<{ project: ProjectDetail }>>> => {
    return api.get(`/projects/${id}`)
  },

  // 创建项目
  createProject: (data: CreateProjectRequest): Promise<AxiosResponse<ApiResponse<{ project: Project }>>> => {
    return api.post('/projects', data)
  },

  // 更新项目
  updateProject: (id: number, data: Partial<CreateProjectRequest>): Promise<AxiosResponse<ApiResponse>> => {
    return api.put(`/projects/${id}`, data)
  },

  // 删除项目
  deleteProject: (id: number): Promise<AxiosResponse<ApiResponse>> => {
    return api.delete(`/projects/${id}`)
  }
}

export const aiAPI = {
  // 生成大纲
  generateOutline: (data: GenerateOutlineRequest): Promise<AxiosResponse<ApiResponse<GenerateOutlineResponse>>> => {
    return api.post('/generate-outline', data)
  },

  // 生成PPTX – returns binary blob (not JSON) for large-file compatibility
  generatePPTX: (data: PPTXGenerationRequest): Promise<AxiosResponse<Blob>> => {
    return api.post('/generate-pptx', data, {
      timeout: 600000,         // 10 min for image generation
      responseType: 'blob'    // binary download, avoids base64 memory issues
    })
  },

  // 上传文件
  uploadFile: (file: File): Promise<AxiosResponse<ApiResponse<FileUploadResponse>>> => {
    const formData = new FormData()
    formData.append('file', file)
    
    return api.post('/upload-file', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  }
}

export const utilsAPI = {
  // 健康检查
  healthCheck: (): Promise<AxiosResponse<ApiResponse<{ status: string; timestamp: string }>>> => {
    return api.get('/health')
  }
}

export default api