/**
 * 请求分析器 - 用于对比浏览器请求与直接API调用的差异
 */

export interface RequestAnalysis {
  url: string;
  method: string;
  headers: Record<string, string>;
  body?: unknown;
  timestamp: string;
  source: 'browser' | 'direct';
}

export class RequestAnalyzer {
  private static instance: RequestAnalyzer;
  private requests: RequestAnalysis[] = [];

  static getInstance(): RequestAnalyzer {
    if (!RequestAnalyzer.instance) {
      RequestAnalyzer.instance = new RequestAnalyzer();
    }
    return RequestAnalyzer.instance;
  }

  logRequest(request: RequestAnalysis) {
    this.requests.push(request);
    console.log(`[${request.source.toUpperCase()}] ${request.method} ${request.url}`, {
      headers: request.headers,
      body: request.body
    });
  }

  compareRequests(urlPattern: string): void {
    const browserRequests = this.requests.filter(r => 
      r.source === 'browser' && r.url.includes(urlPattern)
    );
    const directRequests = this.requests.filter(r => 
      r.source === 'direct' && r.url.includes(urlPattern)
    );

    if (browserRequests.length === 0 || directRequests.length === 0) {
      console.warn('无法找到足够的请求进行对比');
      return;
    }

    const latestBrowser = browserRequests[browserRequests.length - 1];
    const latestDirect = directRequests[directRequests.length - 1];

    console.log('=== 请求对比分析 ===');
    console.log('浏览器请求:', latestBrowser);
    console.log('直接API请求:', latestDirect);
    
    // 详细对比
    this.compareHeaders(latestBrowser.headers, latestDirect.headers);
    this.compareBodies(latestBrowser.body, latestDirect.body);
  }

  private compareHeaders(browserHeaders: Record<string, string>, directHeaders: Record<string, string>): void {
    console.log('\n=== 请求头对比 ===');
    
    const allKeys = new Set([...Object.keys(browserHeaders), ...Object.keys(directHeaders)]);
    
    allKeys.forEach(key => {
      const browserValue = browserHeaders[key];
      const directValue = directHeaders[key];
      
      if (browserValue !== directValue) {
        console.log(`🔍 差异发现 - ${key}:`);
        console.log(`  浏览器: ${browserValue}`);
        console.log(`  直接API: ${directValue}`);
      } else {
        console.log(`✅ 相同 - ${key}: ${browserValue}`);
      }
    });
  }

  private compareBodies(browserBody: unknown, directBody: unknown): void {
    console.log('\n=== 请求体对比 ===');
    
    const browserBodyStr = JSON.stringify(browserBody, null, 2);
    const directBodyStr = JSON.stringify(directBody, null, 2);
    
    if (browserBodyStr !== directBodyStr) {
      console.log('🔍 请求体差异:');
      console.log('浏览器请求体:', browserBody);
      console.log('直接API请求体:', directBody);
    } else {
      console.log('✅ 请求体相同');
    }
  }

  clear(): void {
    this.requests = [];
  }

  export(): RequestAnalysis[] {
    return [...this.requests];
  }
}

// 全局请求分析器实例
export const requestAnalyzer = RequestAnalyzer.getInstance();