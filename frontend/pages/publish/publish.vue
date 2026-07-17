<template>
  <view class="container">
    <view class="form-card">
      <view class="form-item">
        <text class="label">任务标题</text>
        <input v-model="form.title" placeholder="例如：陪我去医院看病" class="input" />
      </view>
      <view class="form-item">
        <text class="label">详细描述</text>
        <textarea v-model="form.description" placeholder="描述具体需求..." class="textarea" />
      </view>
      <view class="form-item">
        <text class="label">任务分类</text>
        <picker mode="selector" :range="categories" :value="categoryIndex" @change="onCategoryChange">
          <view class="picker">{{ form.category || '请选择' }}</view>
        </picker>
      </view>
      <view class="form-item">
        <text class="label">约定时间</text>
        <picker mode="multiSelector" :range="timeRange" :value="timeIndex" @change="onTimeChange" @columnchange="onTimeColumnChange">
          <view class="picker">{{ form.meet_time || '请选择' }}</view>
        </picker>
      </view>
      <view class="form-item">
        <text class="label">预计耗时(分钟)</text>
        <input v-model="form.estimated_duration" type="number" placeholder="60" class="input" />
      </view>
      <view class="form-item">
        <text class="label">详细地址</text>
        <input v-model="form.address" placeholder="输入地址或地图选点" class="input" />
      </view>
      <view class="form-item">
        <text class="label">报酬金额(元)</text>
        <input v-model="form.reward" type="digit" placeholder="例如：50" class="input" />
      </view>
      <view class="form-item">
        <text class="label">违约金(元)</text>
        <input v-model="form.penalty" type="digit" placeholder="最低20元" class="input" />
        <text class="tip">最低20元，用于约束双方履约</text>
      </view>
    </view>

    <view class="summary">
      <text>需支付总额：¥{{ totalAmount }}</text>
      <text class="sub">（报酬+违约金，平台托管）</text>
    </view>

    <button class="submit-btn" @click="showPay">提交并支付</button>

    <!-- 模拟支付弹窗 -->
    <view class="mask" v-if="showPayModal" @click="showPayModal = false">
      <view class="pay-modal" @click.stop>
        <text class="pay-title">确认支付</text>
        <text class="pay-amount">¥{{ totalAmount }}</text>
        <text class="pay-desc">平台将托管该笔资金，任务完成后结算</text>
        <button class="pay-btn" @click="confirmPay">立即支付</button>
        <button class="cancel-btn" @click="showPayModal = false">取消</button>
      </view>
    </view>
  </view>
</template>

<script>
export default {
  data() {
    return {
      form: {
        title: '',
        description: '',
        category: '',
        meet_time: '',
        estimated_duration: 60,
        address: '',
        reward: '',
        penalty: ''
      },
      categories: ['砍价', '陪同', '谈判', '排队', '其他'],
      categoryIndex: 0,
      showPayModal: false,
      timeRange: [
        Array.from({length:7},(_,i)=> `${i+1}天后`),
        Array.from({length:24},(_,i)=> `${i}点`),
        ['00分','30分']
      ],
      timeIndex: [0, 12, 0]
    }
  },
  computed: {
    totalAmount() {
      const r = parseFloat(this.form.reward) || 0
      const p = parseFloat(this.form.penalty) || 0
      return (r + p).toFixed(2)
    }
  },
  methods: {
    onCategoryChange(e) {
      this.categoryIndex = e.detail.value
      this.form.category = this.categories[this.categoryIndex]
    },
    onTimeChange(e) {
      const [d, h, m] = e.detail.value
      const days = parseInt(this.timeRange[0][d])
      const hour = parseInt(this.timeRange[1][h])
      const minute = this.timeRange[2][m] === '30分' ? 30 : 0
      const date = new Date()
      date.setDate(date.getDate() + days)
      date.setHours(hour, minute, 0, 0)
      this.form.meet_time = date.toISOString()
    },
    onTimeColumnChange(e) {},
    showPay() {
      if (!this.form.title || !this.form.category || !this.form.meet_time) {
        uni.showToast({ title: '请填写完整信息', icon: 'none' })
        return
      }
      const p = parseFloat(this.form.penalty) || 0
      if (p < 20) {
        uni.showToast({ title: '违约金最低20元', icon: 'none' })
        return
      }
      this.showPayModal = true
    },
    async confirmPay() {
      try {
        const res = await uni.$request({
          url: '/tasks/publish',
          method: 'POST',
          data: {
            ...this.form,
            reward: parseFloat(this.form.reward),
            penalty: parseFloat(this.form.penalty),
            estimated_duration: parseInt(this.form.estimated_duration)
          }
        })
        uni.showToast({ title: '发布成功', icon: 'success' })
        this.showPayModal = false
        setTimeout(() => {
          uni.switchTab({ url: '/pages/index/index' })
        }, 800)
      } catch (e) {
        console.error(e)
      }
    }
  }
}
</script>

<style scoped>
.container {
  padding: 20rpx 30rpx 60rpx;
}
.form-card {
  background: #fff;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 24rpx;
}
.form-item {
  margin-bottom: 24rpx;
}
.label {
  display: block;
  font-size: 28rpx;
  color: #333;
  margin-bottom: 12rpx;
  font-weight: 500;
}
.input, .textarea, .picker {
  background: #f7f8fa;
  border-radius: 12rpx;
  padding: 20rpx;
  font-size: 28rpx;
  color: #333;
}
.textarea {
  height: 160rpx;
  width: 100%;
  box-sizing: border-box;
}
.tip {
  font-size: 22rpx;
  color: #999;
  margin-top: 8rpx;
}
.summary {
  background: #fff;
  border-radius: 16rpx;
  padding: 30rpx;
  margin-bottom: 30rpx;
  text-align: center;
  font-size: 32rpx;
  color: #FF7E67;
  font-weight: 700;
}
.sub {
  display: block;
  font-size: 24rpx;
  color: #999;
  font-weight: 400;
  margin-top: 10rpx;
}
.submit-btn {
  background: #FF7E67;
  color: #fff;
  border-radius: 12rpx;
  font-size: 32rpx;
  font-weight: 600;
}
.mask {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}
.pay-modal {
  background: #fff;
  border-radius: 20rpx;
  padding: 40rpx;
  width: 80%;
  text-align: center;
}
.pay-title {
  font-size: 32rpx;
  color: #333;
  font-weight: 600;
}
.pay-amount {
  display: block;
  font-size: 56rpx;
  color: #FF7E67;
  font-weight: 700;
  margin: 24rpx 0;
}
.pay-desc {
  font-size: 26rpx;
  color: #666;
  margin-bottom: 30rpx;
}
.pay-btn {
  background: #4A90E2;
  color: #fff;
  border-radius: 12rpx;
  margin-bottom: 16rpx;
}
.cancel-btn {
  background: #f2f2f2;
  color: #666;
  border-radius: 12rpx;
}
</style>
