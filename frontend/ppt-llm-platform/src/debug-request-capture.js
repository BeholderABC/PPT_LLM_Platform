// 请求捕获工具 - 用于调试浏览器请求
(function() {
    // 保存原始的fetch和XMLHttpRequest
    const originalFetch = window.fetch;
    const originalXHR = window.XMLHttpRequest;
    
    // 重写fetch
    window.fetch = function(...args) {
        console.log('=== FETCH请求捕获 ===');
        console.log('URL:', args[0]);
        console.log('Options:', args[1]);
        
        return originalFetch.apply(this, args).then(response => {
            console.log('FETCH响应状态:', response.status);
            console.log('FETCH响应头:', Object.fromEntries(response.headers.entries()));
            return response;
        }).catch(error => {
            console.error('FETCH错误:', error);
            throw error;
        });
    };
    
    // 重写XMLHttpRequest
    const OriginalXHR = window.XMLHttpRequest;
    window.XMLHttpRequest = function() {
        const xhr = new OriginalXHR();
        const originalOpen = xhr.open;
        const originalSend = xhr.send;
        const originalSetRequestHeader = xhr.setRequestHeader;
        
        let method, url, headers = {};
        
        xhr.open = function(m, u) {
            method = m;
            url = u;
            return originalOpen.apply(this, arguments);
        };
        
        xhr.setRequestHeader = function(name, value) {
            headers[name] = value;
            return originalSetRequestHeader.apply(this, arguments);
        };
        
        xhr.send = function(data) {
            console.log('=== XHR请求捕获 ===');
            console.log('方法:', method);
            console.log('URL:', url);
            console.log('请求头:', headers);
            console.log('请求数据:', data);
            
            xhr.addEventListener('loadstart', function() {
                console.log('XHR开始请求');
            });
            
            xhr.addEventListener('load', function() {
                console.log('XHR响应状态:', xhr.status);
                console.log('XHR响应头:', xhr.getAllResponseHeaders());
                console.log('XHR响应数据:', xhr.responseText);
            });
            
            xhr.addEventListener('error', function() {
                console.error('XHR错误:', xhr.statusText);
            });
            
            return originalSend.apply(this, arguments);
        };
        
        return xhr;
    };
    
    console.log('请求捕获工具已激活！');
    console.log('所有网络请求将在控制台显示详细信息');
})();