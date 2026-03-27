<template>
  <div class="dormitory-list-container">
    <!-- 操作区域 -->
    <el-card class="filter-card">
      <el-row type="flex" justify="space-between" align="middle">
        <el-col :span="16">
          <el-form :inline="true" :model="queryParams" class="filter-form">
            <el-form-item label="搜索">
              <el-input
                v-model="queryParams.search"
                placeholder="宿舍楼名称"
                clearable
                style="width: 180px"
                @keyup.enter.native="handleSearch"
              />
            </el-form-item>
            <el-form-item label="区域">
              <el-select
                v-model="queryParams.area"
                placeholder="全部区域"
                clearable
                style="width: 140px"
              >
                <el-option
                  v-for="area in areaOptions"
                  :key="area"
                  :label="area"
                  :value="area"
                />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" icon="el-icon-search" @click="handleSearch">
                搜索
              </el-button>
              <el-button icon="el-icon-refresh" @click="handleReset">
                重置
              </el-button>
            </el-form-item>
          </el-form>
        </el-col>
        <el-col :span="8" style="text-align: right">
          <el-button type="primary" icon="el-icon-plus" @click="handleAdd">
            新增宿舍楼
          </el-button>
        </el-col>
      </el-row>
    </el-card>

    <!-- 宿舍楼表格 -->
    <el-card class="table-card">
      <el-table
        v-loading="loading"
        :data="filteredList"
        style="width: 100%"
        border
      >
        <el-table-column prop="id" label="ID" width="80" align="center" />
        <el-table-column prop="name" label="宿舍楼名称" min-width="150" />
        <el-table-column prop="area" label="所属区域" width="120" align="center">
          <template slot-scope="scope">
            <el-tag v-if="scope.row.area" type="info" size="small">
              {{ scope.row.area }}
            </el-tag>
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100" align="center">
          <template slot-scope="scope">
            <el-tag :type="scope.row.is_active ? 'success' : 'danger'" size="small">
              {{ scope.row.is_active ? '启用' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="创建时间" width="160" align="center">
          <template slot-scope="scope">
            {{ formatTime(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" align="center" fixed="right">
          <template slot-scope="scope">
            <el-button type="text" size="small" @click="handleEdit(scope.row)">
              编辑
            </el-button>
            <el-button
              type="text"
              size="small"
              :class="scope.row.is_active ? 'text-warning' : 'text-success'"
              @click="handleToggleStatus(scope.row)"
            >
              {{ scope.row.is_active ? '停用' : '启用' }}
            </el-button>
            <el-button
              type="text"
              size="small"
              class="text-danger"
              @click="handleDelete(scope.row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新增/编辑弹窗 -->
    <el-dialog
      :title="dialogTitle"
      :visible.sync="dialogVisible"
      width="500px"
      :close-on-click-modal="false"
      @close="handleDialogClose"
    >
      <el-form
        ref="dormitoryForm"
        :model="dormitoryForm"
        :rules="formRules"
        label-width="100px"
      >
        <el-form-item label="宿舍楼名称" prop="name">
          <el-input v-model="dormitoryForm.name" placeholder="请输入宿舍楼名称" />
        </el-form-item>
        <el-form-item label="所属区域" prop="area">
          <el-select
            v-model="dormitoryForm.area"
            placeholder="请选择或输入区域"
            filterable
            allow-create
            style="width: 100%"
          >
            <el-option
              v-for="area in areaOptions"
              :key="area"
              :label="area"
              :value="area"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="状态" prop="is_active">
          <el-switch
            v-model="dormitoryForm.is_active"
            active-text="启用"
            inactive-text="停用"
          />
        </el-form-item>
      </el-form>
      <span slot="footer" class="dialog-footer">
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">
          确定
        </el-button>
      </span>
    </el-dialog>
  </div>
</template>

<script>
import {
  getDormitoryList,
  createDormitory,
  updateDormitory,
  deleteDormitory
} from '@/api/location'

export default {
  name: 'DormitoryList',
  data() {
    return {
      loading: false,
      submitLoading: false,
      dormitoryList: [],
      queryParams: {
        search: '',
        area: ''
      },
      dialogVisible: false,
      dialogType: 'add',
      dormitoryForm: {
        id: null,
        name: '',
        area: '',
        is_active: true
      },
      formRules: {
        name: [
          { required: true, message: '请输入宿舍楼名称', trigger: 'blur' },
          { min: 1, max: 64, message: '长度在 1 到 64 个字符', trigger: 'blur' }
        ]
      }
    }
  },
  computed: {
    dialogTitle() {
      return this.dialogType === 'add' ? '新增宿舍楼' : '编辑宿舍楼'
    },
    areaOptions() {
      const areas = new Set()
      this.dormitoryList.forEach(item => {
        if (item.area) {
          areas.add(item.area)
        }
      })
      return Array.from(areas).sort()
    },
    filteredList() {
      let list = this.dormitoryList
      if (this.queryParams.search) {
        const search = this.queryParams.search.toLowerCase()
        list = list.filter(item =>
          item.name.toLowerCase().includes(search)
        )
      }
      if (this.queryParams.area) {
        list = list.filter(item => item.area === this.queryParams.area)
      }
      return list
    }
  },
  created() {
    this.fetchDormitoryList()
  },
  methods: {
    async fetchDormitoryList() {
      this.loading = true
      try {
        const res = await getDormitoryList()
        if (res.code === 0) {
          this.dormitoryList = res.data || []
        } else {
          this.$message.error(res.message || '获取宿舍楼列表失败')
        }
      } catch (error) {
        console.error('获取宿舍楼列表失败:', error)
        this.$message.error('获取宿舍楼列表失败')
      } finally {
        this.loading = false
      }
    },
    handleSearch() {
      // 前端过滤，无需重新请求
    },
    handleReset() {
      this.queryParams = { search: '', area: '' }
    },
    handleAdd() {
      this.dialogType = 'add'
      this.dormitoryForm = {
        id: null,
        name: '',
        area: '',
        is_active: true
      }
      this.dialogVisible = true
    },
    handleEdit(row) {
      this.dialogType = 'edit'
      this.dormitoryForm = {
        id: row.id,
        name: row.name,
        area: row.area || '',
        is_active: row.is_active
      }
      this.dialogVisible = true
    },
    handleDialogClose() {
      this.$refs.dormitoryForm && this.$refs.dormitoryForm.resetFields()
    },
    async handleSubmit() {
      try {
        await this.$refs.dormitoryForm.validate()
      } catch (e) {
        return
      }

      this.submitLoading = true
      try {
        const data = {
          name: this.dormitoryForm.name,
          area: this.dormitoryForm.area,
          is_active: this.dormitoryForm.is_active
        }

        let res
        if (this.dialogType === 'add') {
          res = await createDormitory(data)
        } else {
          res = await updateDormitory(this.dormitoryForm.id, data)
        }

        if (res.code === 0) {
          this.$message.success(this.dialogType === 'add' ? '新增成功' : '更新成功')
          this.dialogVisible = false
          this.fetchDormitoryList()
        } else {
          this.$message.error(res.message || '操作失败')
        }
      } catch (error) {
        console.error('操作失败:', error)
        this.$message.error('操作失败')
      } finally {
        this.submitLoading = false
      }
    },
    async handleToggleStatus(row) {
      const action = row.is_active ? '停用' : '启用'
      try {
        await this.$confirm(`确定要${action}该宿舍楼吗？`, '提示', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })

        const res = await updateDormitory(row.id, {
          name: row.name,
          area: row.area,
          is_active: !row.is_active
        })

        if (res.code === 0) {
          this.$message.success(`${action}成功`)
          this.fetchDormitoryList()
        } else {
          this.$message.error(res.message || `${action}失败`)
        }
      } catch (e) {
        if (e !== 'cancel') {
          console.error('操作失败:', e)
        }
      }
    },
    async handleDelete(row) {
      try {
        await this.$confirm('确定要删除该宿舍楼吗？删除后不可恢复。', '警告', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })

        const res = await deleteDormitory(row.id)
        if (res.code === 0) {
          this.$message.success('删除成功')
          this.fetchDormitoryList()
        } else {
          this.$message.error(res.message || '删除失败')
        }
      } catch (e) {
        if (e !== 'cancel') {
          console.error('删除失败:', e)
        }
      }
    },
    formatTime(time) {
      if (!time) return '-'
      return time.replace('T', ' ').substring(0, 19)
    }
  }
}
</script>

<style lang="scss" scoped>
.dormitory-list-container {
  .filter-card {
    margin-bottom: 20px;

    .filter-form {
      margin-bottom: -18px;
    }
  }

  .table-card {
    .text-muted {
      color: #C0C4CC;
    }

    .text-warning {
      color: #E6A23C;
    }

    .text-success {
      color: #67C23A;
    }

    .text-danger {
      color: #F56C6C;
    }
  }
}
</style>
