<template>
  <view class="container">
    <view class="header">
      <image class="avatar" :src="user.avatar || '/static/logo.png'" />
      <view class="info">
        <text class="nickname">{{ user.nickname || '未登录' }}</text>
        <view class="credit">
          <text class="star">★</text>
          <text>信用分 {{ user.credit_score || 100 }}</text>
        </view>
      </view>
    </view>

    <view class="menu-card">
      <view class="menu-item" @click="goCertify">
        <text>实名认证</text>
        <text class="menu-right">{{ user.is_certified ? '已认证' : '未认证' }} ></text>
      </view>
      <view class="menu-item" @click="goWallet">
        <text>我的钱包</text>
        <text class="menu-right">余额 ¥{{ user.balance || 0 }} ></text>
      </view>
      <view class="menu-item">
        <text>冻结资金</text>
        <text class="menu-right">¥{{ user.frozen_balance || 0 }}</text>
      </view>
    </view>

    <view class="menu-card">
      <view class="menu-item" @click="mockRecharge">
        <text>模拟充值</text>
        <text class="menu-right">+100元 ></text>
      </view>
    </view>

    <button v-if="!token" class="login-btn" @click="login">手机号登录</button>
  </view>
</template>

<script>
export default {
  data() {
    return {
      user: {},
      token: ''
    }
  },
  onShow() {
    this.token = uni.getStorageSync('token') || ''
    if (this.token) {
      this.fetchProfile()
    }
  },
  methods: {
    async fetchProfile() {
      try {
        const res = await uni.$request({ url: '/user/profile' })
        this.user = res.data
        uni.setStorageSync('profile', this.user)
      } catch (e) {
        console.error(e)
      }
    },
    async login() {
      uni.showModal({
        title: '模拟登录',
        content: '输入手机号',
        editable: true,
        success: async (r) => {
          if (r.confirm && r.content) {
            try {
              const res = await uni.$request({
                url: '/auth/login',
                method: 'POST',
                data: { phone: r.content, code: '123456' }
              })
              uni.setStorageSync('token', res.data.token)
              uni.setStorageSync('profile', res.data.user)
              this.token = res.data.token
              this.user = res.data.user
              uni.showToast({ title: '登录成功', icon: 'success' })
            } catch (e) {}
          }
        }
      })
    },
    goCertify() {
      if (this.user.is_certified) {
        uni.showToast({ title: '已认证', icon: 'none' })
        return
      }
      uni.showModal({
        title: '实名认证',
        content: '输入真实姓名',
        editable: true,
        success: (r) => {
          if (r.confirm && r.content) {
            const name = r.content
            uni.showModal({
              title: '身份证号',
              content: '输入身份证号',
              editable: true,
              success: async (r2) => {
                if (r2.confirm && r2.content) {
                  try {
                    await uni.$request({
                      url: '/user/certify',
                      method: 'POST',
                      data: { real_name: name, id_card: r2.content }
                    })
                    uni.showToast({ title: '认证成功', icon: 'success' })
                    this.fetchProfile()
                  } catch (e) {}
                }
              }
            })
          }
        }
      })
    },
    goWallet() {
      uni.showToast({ title: `余额: ¥${this.user.balance || 0}\n冻结: ¥${this.user.frozen_balance || 0}`, icon: 'none' })
    },
    async mockRecharge() {
      try {
        await uni.$request({
          url: '/payment/mock_recharge?amount=100',
          method: 'POST'
        })
        uni.showToast({ title: '充值100元', icon: 'success' })
        this.fetchProfile()
      } catch (e) {}
    }
  }
}
</script>

<style scoped>
.container {
  padding: 30rpx;
}
.header {
  display: flex;
  align-items: center;
  background: linear-gradient(135deg, #FF7E67, #ff9e8e);
  border-radius: 20rpx;
  padding: 40rpx;
  margin-bottom: 30rpx;
}
.avatar {
  width: 120rpx;
  height: 120rpx;
  border-radius: 60rpx;
  border: 4rpx solid #fff;
  margin-right: 24rpx;
}
.info {
  flex: 1;
}
.nickname {
  display: block;
  font-size: 36rpx;
  color: #fff;
  font-weight: 600;
  margin-bottom: 10rpx;
}
.credit {
  display: inline-flex;
  align-items: center;
  background: rgba(255,255,255,0.25);
  padding: 6rpx 16rpx;
  border-radius: 20rpx;
  font-size: 24rpx;
  color: #fff;
}
.star {
  color: #ffe082;
  margin-right: 6rpx;
}
.menu-card {
  background: #fff;
  border-radius: 16rpx;
  padding: 0 24rpx;
  margin-bottom: 20rpx;
}
.menu-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 28rpx 0;
  border-bottom: 1rpx solid #f2f2f2;
  font-size: 30rpx;
  color: #333;
}
.menu-item:last-child {
  border-bottom: none;
}
.menu-right {
  color: #999;
  font-size: 28rpx;
}
.login-btn {
  margin-top: 40rpx;
  background: #4A90E2;
  color: #fff;
  border-radius: 12rpx;
  font-size: 32rpx;
}
</style>
