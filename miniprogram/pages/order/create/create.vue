<template>
  <view class="container">
    <!-- 表单区域 -->
    <view class="form-section">
      <!-- 快递站选择 -->
      <view class="form-item">
        <view class="form-label">
          <text class="label-text">快递站点</text>
          <text class="required">*</text>
        </view>
        <picker 
          mode="selector" 
          :range="stationList" 
          range-key="name"
          @change="handleStationChange"
        >
          <view class="picker-wrapper">
            <text :class="['picker-text', !selectedStation ? 'placeholder' : '']">
              {{ selectedStation ? selectedStation.name : '请选择快递站点' }}
            </text>
            <text class="picker-arrow">▼</text>
          </view>
        </picker>
        <view v-if="selectedStation && selectedStation.address" class="form-hint">
          <text class="hint-icon">📍</text>
          <text class="hint-text">{{ selectedStation.address }}</text>
        </view>
      </view>

      <!-- 宿舍楼选择 -->
      <view class="form-item">
        <view class="form-label">
          <text class="label-text">配送宿舍</text>
          <text class="required">*</text>
        </view>
        <picker 
          mode="selector" 
          :range="dormitoryList" 
          range-key="displayName"
          @change="handleDormitoryChange"
        >
          <view class="picker-wrapper">
            <text :class="['picker-text', !selectedDormitory ? 'placeholder' : '']">
              {{ selectedDormitory ? selectedDormitory.displayName : '请选择宿舍楼' }}
            </text>
            <text class="picker-arrow">▼</text>
          </view>
        </picker>
      </view>

      <!-- 取件码 -->
      <view class="form-item">
        <view class="form-label">
          <text class="label-text">取件码</text>
          <text class="required">*</text>
        </view>
        <input 
          v-model="formData.pickup_code"
          type="text"
          maxlength="32"
          placeholder="请输入快递取件码"
          class="form-input"
        />
      </view>

      <!-- 收件人姓名 -->
      <view class="form-item">
        <view class="form-label">
          <text class="label-text">收件人姓名</text>
          <text class="required">*</text>
        </view>
        <input 
          v-model="formData.receiver_name"
          type="text"
          maxlength="32"
          placeholder="请输入收件人姓名"
          class="form-input"
        />
      </view>

      <!-- 详细地址 -->
      <view class="form-item">
        <view class="form-label">
          <text class="label-text">详细地址</text>
          <text class="required">*</text>
        </view>
        <input 
          v-model="formData.address_detail"
          type="text"
          maxlength="128"
          placeholder="请输入详细地址，如：301室"
          class="form-input"
        />
      </view>

      <!-- 备注 -->
      <view class="form-item">
        <view class="form-label">
          <text class="label-text">备注</text>
          <text class="optional">（选填）</text>
        </view>
        <textarea 
          v-model="formData.remark"
          maxlength="200"
          placeholder="请输入备注信息，如：放门口、轻拿轻放等"
          class="form-textarea"
        />
      </view>
    </view>

    <!-- 包裹类型选择 -->
    <view class="package-section">
      <view class="section-title">选择包裹类型</view>
      <view class="package-options">
        <view 
          v-for="item in packageTypes" 
          :key="item.value"
          :class="['package-item', formData.package_type === item.value ? 'active' : '']"
          @click="handlePackageTypeChange(item.value)"
        >
          <view class="package-icon">{{ item.icon }}</view>
          <view class="package-info">
            <text class="package-name">{{ item.label }}</text>
            <text class="package-price">{{ item.priceText }}</text>
          </view>
          <view v-if="formData.package_type === item.value" class="package-check">✓</view>
        </view>
      </view>

      <!-- 紧急订单自定义价格 -->
      <view v-if="formData.package_type === 'urgent'" class="custom-price-section">
        <view class="form-label">
          <text class="label-text">自定义价格</text>
          <text class="required">*</text>
        </view>
        <view class="price-input-wrapper">
          <text class="price-symbol">¥</text>
          <input 
            v-model="formData.custom_price"
            type="digit"
            placeholder="3-50"
            class="price-input"
            @blur="handleCustomPriceBlur"
          />
          <text class="price-unit">元</text>
        </view>
        <text class="price-hint">紧急订单价格范围：3-50元</text>
      </view>
    </view>

    <!-- 价格展示 -->
    <view class="price-section">
      <view class="price-row">
        <text class="price-label">配送费</text>
        <text class="price-value">¥{{ displayPrice }}</text>
      </view>
      <view class="price-row">
        <text class="price-label">跑腿员佣金</text>
        <text class="price-value commission">¥{{ displayCommission }}</text>
      </view>
      <view class="price-divider"></view>
      <view class="price-row total">
        <text class="price-label">需支付</text>
        <text class="price-value">¥{{ displayPrice }}</text>
      </view>
      <view class="balance-info">
        <text class="balance-label">当前余额：</text>
        <text :class="['balance-value', balanceInsufficient ? 'insufficient' : '']">
          ¥{{ balance.toFixed(2) }}
        </text>
        <text v-if="balanceInsufficient" class="recharge-link" @click="goToRecharge">
          去充值
        </text>
      </view>
    </view>

    <!-- 提交按钮 -->
    <view class="submit-section">
      <button 
        class="submit-btn"
        :loading="submitting"
        :disabled="submitting || !isFormValid || balanceInsufficient"
        @click="handleSubmit"
      >
        {{ submitButtonText }}
      </button>
    </view>
  </view>
</template>

<script>
import { orderApi, locationApi, walletApi } from '@/api'
import { checkFaceBindingRequired } from '@/utils'

export default {
  data() {
    return {
      // 人脸绑定状态
      faceChecked: false,
      // 表单数据
      formData: {
        station: null,
        dormitory: null,
        pickup_code: '',
        receiver_name: '',
        address_detail: '',
        remark: '',
        package_type: 'small',
        custom_price: ''
      },
      // 选择列表
      stationList: [],
      dormitoryList: [],
      selectedStation: null,
      selectedDormitory: null,
      // 包裹类型选项
      packageTypes: [
        { value: 'small', label: '小件', icon: '📦', priceText: '¥1.00' },
        { value: 'large', label: '大件', icon: '📫', priceText: '¥2.00' },
        { value: 'urgent', label: '紧急订单', icon: '🚀', priceText: '¥3-50' }
      ],
      // 价格信息
      price: 1.00,
      commission: 0.80,
      // 余额
      balance: 0,
      // 状态
      submitting: false,
      loading: true
    }
  },
  computed: {
    // 表单是否有效
    isFormValid() {
      const hasStation = !!this.formData.station
      const hasDormitory = !!this.formData.dormitory
      const hasPickupCode = !!this.formData.pickup_code.trim()
      const hasReceiverName = !!this.formData.receiver_name.trim()
      const hasAddressDetail = !!this.formData.address_detail.trim()
      
      // 紧急订单需要有效的自定义价格
      if (this.formData.package_type === 'urgent') {
        const customPrice = parseFloat(this.formData.custom_price)
        if (isNaN(customPrice) || customPrice < 3 || customPrice > 50) {
          return false
        }
      }
      
      return hasStation && hasDormitory && hasPickupCode && hasReceiverName && hasAddressDetail
    },
    // 余额是否不足
    balanceInsufficient() {
      return this.balance < this.price
    },
    // 显示价格
    displayPrice() {
      return this.price.toFixed(2)
    },
    // 显示佣金
    displayCommission() {
      return this.commission.toFixed(2)
    },
    // 提交按钮文字
    submitButtonText() {
      if (this.submitting) return '提交中...'
      if (this.balanceInsufficient) return '余额不足'
      return '确认发布'
    }
  },
  onLoad() {
    this.checkFaceAndInit()
  },
  onShow() {
    // 每次显示页面时刷新余额，并重新检查人脸绑定状态
    this.loadBalance()
    // 如果之前未通过人脸检查，重新检查
    if (!this.faceChecked) {
      this.checkFaceAndInit()
    }
  },
  methods: {
    // 检查人脸绑定状态并初始化
    async checkFaceAndInit() {
      const result = await checkFaceBindingRequired({
        title: '需要绑定人脸',
        content: '发布订单需要先绑定人脸，是否前往绑定？'
      })
      
      if (result.hasFace) {
        // 已绑定人脸，正常初始化
        this.faceChecked = true
        this.initData()
      } else if (result.navigated) {
        // 用户选择去绑定，不做任何操作，等待 onShow 重新检查
      } else {
        // 用户取消，返回上一页
        uni.navigateBack()
      }
    },
    
    // 初始化数据
    async initData() {
      this.loading = true
      try {
        await Promise.all([
          this.loadStations(),
          this.loadDormitories(),
          this.loadBalance(),
          this.loadUserInfo()
        ])
      } catch (error) {
        console.error('初始化数据失败:', error)
      } finally {
        this.loading = false
      }
    },
    
    // 加载快递站列表
    async loadStations() {
      try {
        const res = await locationApi.getStations()
        // 后端返回格式: { code: 0, data: [...] }
        if (res.code === 0) {
          this.stationList = res.data || []
        } else {
          this.stationList = []
        }
      } catch (error) {
        console.error('加载快递站列表失败:', error)
        uni.showToast({ title: '加载快递站失败', icon: 'none' })
      }
    },
    
    // 加载宿舍楼列表
    async loadDormitories() {
      try {
        const res = await locationApi.getDormitories()
        // 后端返回格式: { code: 0, data: [...] }
        if (res.code === 0) {
          const list = res.data || []
          // 添加显示名称（区域 + 名称）
          this.dormitoryList = list.map(item => ({
            ...item,
            displayName: item.area ? `${item.area} - ${item.name}` : item.name
          }))
        } else {
          this.dormitoryList = []
        }
      } catch (error) {
        console.error('加载宿舍楼列表失败:', error)
        uni.showToast({ title: '加载宿舍楼失败', icon: 'none' })
      }
    },
    
    // 加载余额
    async loadBalance() {
      try {
        const res = await walletApi.getBalance()
        // 后端返回格式: { code: 0, data: { balance: ..., frozen: ..., available_balance: ... } }
        const data = res.data || res
        this.balance = parseFloat(data.balance) || 0
      } catch (error) {
        console.error('加载余额失败:', error)
        this.balance = 0
      }
    },
    
    // 加载用户信息，预填收件人
    loadUserInfo() {
      try {
        const userInfo = uni.getStorageSync('userInfo')
        if (userInfo) {
          // 预填收件人姓名
          if (userInfo.real_name) {
            this.formData.receiver_name = userInfo.real_name
          } else if (userInfo.nickname) {
            this.formData.receiver_name = userInfo.nickname
          }
          
          // 预填宿舍楼和地址
          if (userInfo.dormitory) {
            this.formData.dormitory = userInfo.dormitory
            this.$nextTick(() => {
              this.selectedDormitory = this.dormitoryList.find(d => d.id === userInfo.dormitory)
            })
          }
          if (userInfo.room_number) {
            this.formData.address_detail = userInfo.room_number
          }
        }
      } catch (error) {
        console.error('加载用户信息失败:', error)
      }
    },
    
    // 处理快递站选择
    handleStationChange(e) {
      const index = e.detail.value
      this.selectedStation = this.stationList[index]
      this.formData.station = this.selectedStation.id
    },
    
    // 处理宿舍楼选择
    handleDormitoryChange(e) {
      const index = e.detail.value
      this.selectedDormitory = this.dormitoryList[index]
      this.formData.dormitory = this.selectedDormitory.id
    },
    
    // 处理包裹类型变更
    handlePackageTypeChange(type) {
      this.formData.package_type = type
      this.updatePrice()
    },
    
    // 处理自定义价格失焦
    handleCustomPriceBlur() {
      this.updatePrice()
    },
    
    // 更新价格
    updatePrice() {
      const packageType = this.formData.package_type
      
      if (packageType === 'small') {
        this.price = 1.00
      } else if (packageType === 'large') {
        this.price = 2.00
      } else if (packageType === 'urgent') {
        const customPrice = parseFloat(this.formData.custom_price)
        if (!isNaN(customPrice) && customPrice >= 3 && customPrice <= 50) {
          this.price = customPrice
        } else {
          this.price = 3.00 // 默认最低价
        }
      }
      
      // 计算佣金（80%）
      this.commission = this.price * 0.80
    },
    
    // 跳转充值页面
    goToRecharge() {
      uni.navigateTo({
        url: '/pages/wallet/recharge/recharge'
      })
    },
    
    // 验证表单
    validateForm() {
      if (!this.formData.station) {
        uni.showToast({ title: '请选择快递站点', icon: 'none' })
        return false
      }
      if (!this.formData.dormitory) {
        uni.showToast({ title: '请选择配送宿舍', icon: 'none' })
        return false
      }
      if (!this.formData.pickup_code.trim()) {
        uni.showToast({ title: '请输入取件码', icon: 'none' })
        return false
      }
      if (!this.formData.receiver_name.trim()) {
        uni.showToast({ title: '请输入收件人姓名', icon: 'none' })
        return false
      }
      if (!this.formData.address_detail.trim()) {
        uni.showToast({ title: '请输入详细地址', icon: 'none' })
        return false
      }
      if (this.formData.package_type === 'urgent') {
        const customPrice = parseFloat(this.formData.custom_price)
        if (isNaN(customPrice) || customPrice < 3 || customPrice > 50) {
          uni.showToast({ title: '紧急订单价格需在3-50元之间', icon: 'none' })
          return false
        }
      }
      if (this.balanceInsufficient) {
        uni.showToast({ title: '余额不足，请先充值', icon: 'none' })
        return false
      }
      return true
    },
    
    // 提交订单
    async handleSubmit() {
      if (!this.validateForm()) return
      
      // 确认提交
      uni.showModal({
        title: '确认发布订单',
        content: `配送费：¥${this.displayPrice}，确认发布吗？`,
        success: async (res) => {
          if (res.confirm) {
            await this.submitOrder()
          }
        }
      })
    },
    
    // 执行订单提交
    async submitOrder() {
      this.submitting = true
      
      try {
        const data = {
          station_id: this.formData.station,
          dormitory_id: this.formData.dormitory,
          pickup_code: this.formData.pickup_code.trim(),
          receiver_name: this.formData.receiver_name.trim(),
          address_detail: this.formData.address_detail.trim(),
          remark: this.formData.remark.trim(),
          package_type: this.formData.package_type
        }
        
        // 紧急订单添加自定义价格
        if (this.formData.package_type === 'urgent') {
          data.custom_price = parseFloat(this.formData.custom_price)
        }
        
        const res = await orderApi.create(data)
        
        uni.showToast({
          title: '发布成功',
          icon: 'success'
        })
        
        // 跳转到订单详情
        setTimeout(() => {
          uni.redirectTo({
            url: `/pages/order/detail/detail?id=${res.data.id}`
          })
        }, 1500)
      } catch (error) {
        console.error('发布订单失败:', error)
        uni.showToast({
          title: error.message || '发布失败',
          icon: 'none'
        })
      } finally {
        this.submitting = false
      }
    }
  }
}
</script>

<style scoped>
.container {
  min-height: 100vh;
  background-color: #f5f5f5;
  padding-bottom: 120rpx;
}

/* 表单区域 */
.form-section {
  background-color: #ffffff;
  margin: 20rpx;
  border-radius: 16rpx;
  padding: 10rpx 30rpx;
}

.form-item {
  padding: 24rpx 0;
  border-bottom: 1rpx solid #f0f0f0;
}

.form-item:last-child {
  border-bottom: none;
}

.form-label {
  display: flex;
  align-items: center;
  margin-bottom: 16rpx;
}

.label-text {
  font-size: 28rpx;
  color: #333333;
  font-weight: 500;
}

.required {
  color: #f44336;
  margin-left: 8rpx;
}

.optional {
  color: #999999;
  font-size: 24rpx;
  margin-left: 8rpx;
}

.form-input {
  width: 100%;
  height: 80rpx;
  background-color: #f8f8f8;
  border-radius: 8rpx;
  padding: 0 20rpx;
  font-size: 28rpx;
  color: #333333;
  box-sizing: border-box;
}

.form-textarea {
  width: 100%;
  height: 160rpx;
  background-color: #f8f8f8;
  border-radius: 8rpx;
  padding: 20rpx;
  font-size: 28rpx;
  color: #333333;
  box-sizing: border-box;
}

.picker-wrapper {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 80rpx;
  background-color: #f8f8f8;
  border-radius: 8rpx;
  padding: 0 20rpx;
}

.picker-text {
  font-size: 28rpx;
  color: #333333;
}

.picker-text.placeholder {
  color: #999999;
}

.picker-arrow {
  font-size: 24rpx;
  color: #999999;
}

.form-hint {
  display: flex;
  align-items: center;
  margin-top: 12rpx;
  padding: 12rpx 16rpx;
  background-color: #f0f7ff;
  border-radius: 8rpx;
}

.hint-icon {
  font-size: 24rpx;
  margin-right: 8rpx;
}

.hint-text {
  font-size: 24rpx;
  color: #666666;
}

/* 包裹类型选择 */
.package-section {
  background-color: #ffffff;
  margin: 20rpx;
  border-radius: 16rpx;
  padding: 24rpx 30rpx;
}

.section-title {
  font-size: 28rpx;
  font-weight: 500;
  color: #333333;
  margin-bottom: 20rpx;
}

.package-options {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.package-item {
  display: flex;
  align-items: center;
  padding: 24rpx;
  background-color: #f8f8f8;
  border-radius: 12rpx;
  border: 2rpx solid transparent;
  transition: all 0.2s;
}

.package-item.active {
  background-color: #e6f3ff;
  border-color: #007AFF;
}

.package-icon {
  font-size: 40rpx;
  margin-right: 20rpx;
}

.package-info {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.package-name {
  font-size: 28rpx;
  color: #333333;
  font-weight: 500;
}

.package-price {
  font-size: 24rpx;
  color: #666666;
  margin-top: 4rpx;
}

.package-check {
  width: 40rpx;
  height: 40rpx;
  background-color: #007AFF;
  color: #ffffff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24rpx;
}

/* 自定义价格 */
.custom-price-section {
  margin-top: 24rpx;
  padding-top: 24rpx;
  border-top: 1rpx solid #f0f0f0;
}

.price-input-wrapper {
  display: flex;
  align-items: center;
  height: 80rpx;
  background-color: #f8f8f8;
  border-radius: 8rpx;
  padding: 0 20rpx;
}

.price-symbol {
  font-size: 32rpx;
  color: #333333;
  font-weight: 500;
  margin-right: 8rpx;
}

.price-input {
  flex: 1;
  height: 80rpx;
  font-size: 32rpx;
  color: #333333;
  text-align: center;
}

.price-unit {
  font-size: 28rpx;
  color: #666666;
  margin-left: 8rpx;
}

.price-hint {
  font-size: 24rpx;
  color: #999999;
  margin-top: 12rpx;
}

/* 价格展示 */
.price-section {
  background-color: #ffffff;
  margin: 20rpx;
  border-radius: 16rpx;
  padding: 24rpx 30rpx;
}

.price-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12rpx 0;
}

.price-row.total {
  padding-top: 16rpx;
}

.price-label {
  font-size: 28rpx;
  color: #666666;
}

.price-row.total .price-label {
  font-size: 30rpx;
  color: #333333;
  font-weight: 500;
}

.price-value {
  font-size: 28rpx;
  color: #333333;
}

.price-value.commission {
  color: #ff9800;
}

.price-row.total .price-value {
  font-size: 36rpx;
  color: #f44336;
  font-weight: bold;
}

.price-divider {
  height: 1rpx;
  background-color: #f0f0f0;
  margin: 8rpx 0;
}

.balance-info {
  display: flex;
  align-items: center;
  margin-top: 16rpx;
  padding-top: 16rpx;
  border-top: 1rpx dashed #e0e0e0;
}

.balance-label {
  font-size: 26rpx;
  color: #999999;
}

.balance-value {
  font-size: 26rpx;
  color: #333333;
}

.balance-value.insufficient {
  color: #f44336;
}

.recharge-link {
  font-size: 26rpx;
  color: #007AFF;
  margin-left: 16rpx;
}

/* 提交按钮 */
.submit-section {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 20rpx 30rpx;
  padding-bottom: calc(20rpx + env(safe-area-inset-bottom));
  background-color: #ffffff;
  box-shadow: 0 -2rpx 10rpx rgba(0, 0, 0, 0.05);
}

.submit-btn {
  width: 100%;
  height: 96rpx;
  background-color: #007AFF;
  color: #ffffff;
  font-size: 34rpx;
  border-radius: 48rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;
}

.submit-btn:active {
  background-color: #0062cc;
}

.submit-btn[disabled] {
  background-color: #b3d4fc;
}
</style>
