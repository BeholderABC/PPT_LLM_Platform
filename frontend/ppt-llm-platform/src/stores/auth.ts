import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { User, LoginRequest, RegisterRequest, AuthResponse } from '@/services/api'
import { authAPI } from '@/services/api'
import { ElMessage } from 'element-plus'
import { authLogger } from '@/debug-logger'

export const useAuthStore = defineStore('auth', () => {
  // State
  const user = ref<User | null>(null)
  const accessToken = ref<string | null>(null)
  const loading = ref(false)

  // Getters
  const isAuthenticated = computed(() => !!user.value && !!accessToken.value)
  const username = computed(() => user.value?.username || '')

  // Actions
  const setAuthData = (authData: AuthResponse) => {
    console.log('🔍 setAuthData被调用，保存token:', authData.access_token.slice(0, 20) + '...')
    user.value = authData.user
    accessToken.value = authData.access_token
    localStorage.setItem('access_token', authData.access_token)
    localStorage.setItem('user', JSON.stringify(authData.user))
    console.log('✅ token已保存到localStorage:', localStorage.getItem('access_token')?.slice(0, 20) + '...')
  }

  const clearAuthData = () => {
    user.value = null
    accessToken.value = null
    localStorage.removeItem('access_token')
    localStorage.removeItem('user')
  }

  const login = async (credentials: LoginRequest) => {
    loading.value = true
    try {
      console.log('=== LOGIN DEBUG START ===')
      console.log('Input credentials:', { username: credentials.username, password: '[HIDDEN]' })
      
      const response = await authAPI.login(credentials)
      console.log('Full response object:', response)
      console.log('Response status:', response.status)
      console.log('Response data:', response.data)
      
      const responseData = response.data
      console.log('Response data structure:', responseData)
      console.log('Response data keys:', Object.keys(responseData))
      
      // 后端直接返回AuthResponse格式，不是ApiResponse格式
      const rawData = responseData as any; // 类型断言绕过TypeScript检查
      if (rawData?.access_token && rawData?.user) {
        console.log('Using direct AuthResponse format')
        console.log('获取到的access_token:', rawData.access_token.slice(0, 20) + '...')
        const authData: AuthResponse = {
          message: rawData.message || '登录成功',
          access_token: rawData.access_token,
          user: rawData.user
        }
        console.log('调用setAuthData前，localStorage中的token:', localStorage.getItem('access_token')?.slice(0, 20) + '...')
        setAuthData(authData)
        console.log('调用setAuthData后，localStorage中的token:', localStorage.getItem('access_token')?.slice(0, 20) + '...')
        ElMessage.success('登录成功')
        console.log('=== LOGIN DEBUG SUCCESS ===')
        return { success: true }
      }
      else {
        console.log('No valid data structure found')
        throw new Error(`登录失败：无效的数据结构。可用字段: ${Object.keys(responseData).join(', ')}`)
      }
    } catch (error: unknown) {
      console.error('=== LOGIN DEBUG ERROR ===')
      console.error('Full error object:', error)
      console.error('Error type:', typeof error)
      console.error('Error message:', (error as Error)?.message)
      
      const axiosError = error as { response?: { data?: { error?: string }; status?: number }; message?: string }
      let errorMessage = '登录失败，请检查用户名和密码'
      
      if (axiosError.response) {
        errorMessage = axiosError.response.data?.error || `服务器错误: ${axiosError.response.status}`
      } else if (axiosError.message) {
        errorMessage = axiosError.message
      }
      
      console.error('Final error message:', errorMessage)
      ElMessage.error(errorMessage)
      return { success: false, error: errorMessage }
    } finally {
      loading.value = false
      console.log('=== LOGIN DEBUG END ===')
    }
  }

  const register = async (userData: RegisterRequest) => {
    loading.value = true
    try {
      const response = await authAPI.register(userData)
      console.log('Register response:', response)
      
      // 检查响应状态码
      if (response.status === 201 || response.status === 200) {
        const responseData = response.data
        console.log('Register response data:', responseData)
        
        // 后端直接返回AuthResponse格式，不是ApiResponse格式
        if (responseData?.access_token && responseData?.user) {
          console.log('Using direct AuthResponse format')
          const authData: AuthResponse = {
            message: responseData.message || '注册成功',
            access_token: responseData.access_token,
            user: responseData.user
          }
          setAuthData(authData)
          ElMessage.success('注册成功')
          return { success: true }
        } else {
          throw new Error('注册失败：没有返回数据')
        }
      } else {
        throw new Error(`注册失败：状态码 ${response.status}`)
      }
    } catch (error: unknown) {
      console.error('Register error:', error)
      const axiosError = error as { response?: { data?: { error?: string } } }
      const errorMessage = axiosError.response?.data?.error || '注册失败，请重试'
      ElMessage.error(errorMessage)
      return { success: false, error: errorMessage }
    } finally {
      loading.value = false
    }
  }

  const logout = () => {
    clearAuthData()
    ElMessage.success('退出登录成功')
  }

  const initializeAuth = () => {
    const token = localStorage.getItem('access_token')
    const userData = localStorage.getItem('user')
    
    if (token && userData) {
      try {
        accessToken.value = token
        user.value = JSON.parse(userData)
      } catch (error) {
        console.error('Failed to initialize auth data:', error)
        clearAuthData()
      }
    }
  }

  // Initialize auth state from localStorage
  initializeAuth()

  return {
    // State
    user,
    accessToken,
    loading,
    
    // Getters
    isAuthenticated,
    username,
    
    // Actions
    login,
    register,
    logout,
    setAuthData,
    clearAuthData
  }
})