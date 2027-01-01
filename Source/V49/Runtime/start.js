// ES modules served by the local, manifest-backed preview server.
(async () => {
  const lab = !!document.querySelector('#notice')
  if (location.protocol === 'file:') {
    const error = document.querySelector(lab ? '#notice' : '.loading')
    error.textContent = '请使用项目启动器打开本地预览，或运行 python Runtime/serve.py。'
    return
  }
  await import(lab ? './src/lab.js' : './src/main.js')
})().catch(error => {
  window.loadFailure = error.stack
  const notice = document.querySelector('#notice,.loading')
  if (notice) notice.textContent = '无法初始化预览。' + error.message
  console.error(error)
})
