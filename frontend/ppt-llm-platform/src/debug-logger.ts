// 调试日志工具 - 将控制台输出同时写入日志文件
export class DebugLogger {
  private logs: string[] = []
  private enabled = true

  constructor(private module: string) {}

  log(...args: unknown[]) {
    if (!this.enabled) return
    
    const timestamp = new Date().toISOString()
    const message = args.map(arg => 
      typeof arg === 'object' ? JSON.stringify(arg, null, 2) : String(arg)
    ).join(' ')
    
    const logEntry = `[${timestamp}] [${this.module}] ${message}`
    this.logs.push(logEntry)
    
    // 同时输出到控制台
    console.log(`[${this.module}]`, ...args)
    
    // 保存到本地存储（防止丢失）
    this.saveToStorage()
  }

  error(...args: unknown[]) {
    if (!this.enabled) return
    
    const timestamp = new Date().toISOString()
    const message = args.map(arg => 
      typeof arg === 'object' ? JSON.stringify(arg, null, 2) : String(arg)
    ).join(' ')
    
    const logEntry = `[${timestamp}] [${this.module}] [ERROR] ${message}`
    this.logs.push(logEntry)
    
    // 同时输出到控制台
    console.error(`[${this.module}]`, ...args)
    
    // 保存到本地存储
    this.saveToStorage()
  }

  private saveToStorage() {
    try {
      // 只保留最近100条日志
      const recentLogs = this.logs.slice(-100)
      localStorage.setItem('debug_logs', JSON.stringify(recentLogs))
    } catch (e) {
      // 本地存储满了，清空旧日志
      this.logs = this.logs.slice(-50)
      localStorage.setItem('debug_logs', JSON.stringify(this.logs))
    }
  }

  getLogs(): string[] {
    try {
      const stored = localStorage.getItem('debug_logs')
      return stored ? JSON.parse(stored) : []
    } catch (e) {
      return this.logs
    }
  }

  exportLogs(): string {
    return this.getLogs().join('\n')
  }

  clear() {
    this.logs = []
    localStorage.removeItem('debug_logs')
  }

  disable() {
    this.enabled = false
  }

  enable() {
    this.enabled = true
  }
}

// 创建全局调试日志实例
export const authLogger = new DebugLogger('AUTH')
export const apiLogger = new DebugLogger('API')
export const projectLogger = new DebugLogger('PROJECT')

// 重写console方法，同时输出到日志
const originalLog = console.log
const originalError = console.error

console.log = function(...args) {
  originalLog.apply(console, args)
  // 简单的日志记录
  try {
    const message = args.map(arg => 
      typeof arg === 'object' ? JSON.stringify(arg) : String(arg)
    ).join(' ')
    const timestamp = new Date().toISOString()
    const logs = JSON.parse(localStorage.getItem('console_logs') || '[]')
    logs.push(`[${timestamp}] [LOG] ${message}`)
    if (logs.length > 200) logs.shift() // 保持最多200条
    localStorage.setItem('console_logs', JSON.stringify(logs))
  } catch (e) {
    // 忽略错误
  }
}

console.error = function(...args) {
  originalError.apply(console, args)
  // 简单的错误日志记录
  try {
    const message = args.map(arg => 
      typeof arg === 'object' ? JSON.stringify(arg) : String(arg)
    ).join(' ')
    const timestamp = new Date().toISOString()
    const logs = JSON.parse(localStorage.getItem('console_logs') || '[]')
    logs.push(`[${timestamp}] [ERROR] ${message}`)
    if (logs.length > 200) logs.shift() // 保持最多200条
    localStorage.setItem('console_logs', JSON.stringify(logs))
  } catch (e) {
    // 忽略错误
  }
}

// 导出查看日志的函数
export function getAllLogs(): string {
  const debugLogs = JSON.parse(localStorage.getItem('debug_logs') || '[]')
  const consoleLogs = JSON.parse(localStorage.getItem('console_logs') || '[]')
  return [...debugLogs, ...consoleLogs].join('\n')
}

export function downloadLogs(): void {
  const logs = getAllLogs()
  const blob = new Blob([logs], { type: 'text/plain' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `debug-logs-${new Date().toISOString().slice(0, 19).replace(/:/g, '-')}.txt`
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}