# path-doctor

命令明明装了，终端却说找不到。常见原因是 PATH 里有重复，或者某条指向已经删掉的目录，后面的有效路径被挡住。

```powershell
python path_doctor.py
python path_doctor.py --which user
python path_doctor.py --which machine
```

默认看当前进程实际拿到的 PATH。`--which user` 看用户环境变量，`--which machine` 看系统环境变量。系统那份有时需要管理员才能读。

重复的会列出来。目录不存在的会列出来。如果某条其实是一个文件而不是目录，也会列出来。

不修改 PATH。退出码 1 表示有问题，0 表示这三项是干净的。

## 许可

MIT
