/**
 * 直接API测试器 - 用于与浏览器请求进行对比
 * 模拟Python脚本的行为但用TypeScript实现
 */

import { requestAnalyzer } from './request-analyzer'
import type { RequestAnalysis } from './request-analyzer'

export class DirectAPITester {
  private baseURL: string
  
  constructor(baseURL: string = 'http://localhost:5000/api') {
    this.baseURL = baseURL
  }

  async login(username: string, password: string): Promise<string | null> {
    const url = `${this.baseURL}/login`
    const body = { username, password }
    
    // 记录直接API请求
    const requestAnalysis: RequestAnalysis = {
      url: '/login',
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'User-Agent': 'DirectAPITester/1.0'
      },
      body,
      timestamp: new Date().toISOString(),
      source: 'direct'
    }
    
    requestAnalyzer.logRequest(requestAnalysis)
    console.log('🔍 直接API请求详情:', requestAnalysis)
    
    try {
      const response = await fetch(url, {
        method: 'POST',
        headers: requestAnalysis.headers,
        body: JSON.stringify(body)
      })
      
      const data = await response.json()
      console.log('🔍 直接API响应:', {
        status: response.status,
        data: data
      })
      
      if (response.ok && data.access_token) {
        return data.access_token
      }
      return null
    } catch (error) {
      console.error('直接API请求失败:', error)
      return null
    }
  }

  async getProjects(token: string): Promise<boolean> {
    const url = `${this.baseURL}/projects`
    
    // 记录直接API请求 - 模拟浏览器的Accept头
    const requestAnalysis: RequestAnalysis = {
      url: '/projects',
      method: 'GET',
      headers: {
        'Authorization': `Bearer ${token}`,
        'User-Agent': 'DirectAPITester/1.0',
        'Accept': 'application/json, text/plain, */*'  // 添加浏览器Accept头
      },
      timestamp: new Date().toISOString(),
      source: 'direct'
    }
    
    requestAnalyzer.logRequest(requestAnalysis)
    console.log('🔍 直接API请求详情:', requestAnalysis)
    
    try {
      const response = await fetch(url, {
        method: 'GET',
        headers: requestAnalysis.headers
      })
      
      const data = await response.json()
      console.log('🔍 直接API响应:', {
        status: response.status,
        data: data
      })
      
      return response.ok
    } catch (error) {
      console.error('直接API请求失败:', error)
      return false
    }
  }

  async generateOutline(token: string, content: string): Promise<boolean> {
    const url = `${this.baseURL}/generate-outline`
    const body = { content }
    
    // 记录直接API请求 - 模拟浏览器的Accept头
    const requestAnalysis: RequestAnalysis = {
      url: '/generate-outline',
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json',
        'User-Agent': 'DirectAPITester/1.0',
        'Accept': 'application/json, text/plain, */*'  // 添加浏览器Accept头
      },
      body,
      timestamp: new Date().toISOString(),
      source: 'direct'
    }
    
    requestAnalyzer.logRequest(requestAnalysis)
    console.log('🔍 直接API请求详情:', requestAnalysis)
    
    try {
      const response = await fetch(url, {
        method: 'POST',
        headers: requestAnalysis.headers,
        body: JSON.stringify(body)
      })
      
      const data = await response.json()
      console.log('🔍 直接API响应:', {
        status: response.status,
        data: data
      })
      
      return response.ok
    } catch (error) {
      console.error('直接API请求失败:', error)
      return false
    }
  }

  // 运行完整的对比测试
  async runComparisonTest(): Promise<void> {
    console.log('🚀 开始直接API vs 浏览器请求对比测试')
    
    // 1. 测试登录
    console.log('\n=== 测试登录 ===')
    const token = await this.login('testuser', 'test123')
    
    if (!token) {
      console.error('❌ 登录失败，无法继续测试')
      return
    }
    
    // 2. 测试获取项目列表
    console.log('\n=== 测试获取项目列表 ===')
    await this.getProjects(token)
    
    // 3. 测试生成大纲
    console.log('\n=== 测试生成大纲 ===')
    await this.generateOutline(token, '测试内容')
    
    console.log('\n🎯 对比测试完成！现在可以比较浏览器和直接API的请求差异了。')
  }
}

// 创建全局测试器实例
export const directAPITester = new DirectAPITester()

// 在浏览器控制台中可用的测试函数
declare global {
  interface Window {
    runDirectAPITest: () => void;
    directAPITester: DirectAPITester;
  }
}

window.runDirectAPITest = () => {
  directAPITester.runComparisonTest()
}

window.directAPITester = directAPITester

console.log('🎯 直接API测试器已加载！在控制台输入 runDirectAPITest() 开始对比测试')
