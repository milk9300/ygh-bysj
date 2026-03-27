"""
钱包模型
包含 Wallet（钱包）和 Transaction（交易记录）模型
"""

from django.db import models
from django.conf import settings
from decimal import Decimal


class Wallet(models.Model):
    """
    钱包模型
    每个用户拥有一个钱包，用于管理虚拟余额
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='wallet',
        verbose_name='用户'
    )
    balance = models.DecimalField(
        '余额',
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00')
    )
    frozen = models.DecimalField(
        '冻结金额',
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text='提现申请中的金额'
    )
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'wallets'
        verbose_name = '钱包'
        verbose_name_plural = verbose_name
    
    def __str__(self):
        return f'{self.user} 的钱包 - 余额: {self.balance}'
    
    @property
    def available_balance(self):
        """可用余额（总余额 - 冻结金额）"""
        return self.balance - self.frozen
    
    def recharge(self, amount, description='充值'):
        """
        充值操作
        
        Args:
            amount: 充值金额（必须为正数）
            description: 交易描述
            
        Returns:
            Transaction: 创建的交易记录
            
        Raises:
            ValueError: 金额无效时抛出
        """
        amount = Decimal(str(amount))
        if amount <= 0:
            raise ValueError('充值金额必须大于0')
        
        self.balance += amount
        self.save(update_fields=['balance', 'updated_at'])
        
        return Transaction.objects.create(
            wallet=self,
            type=Transaction.TYPE_RECHARGE,
            amount=amount,
            balance_after=self.balance,
            description=description
        )
    
    def pay(self, amount, order_id=None, description='支付'):
        """
        支付操作
        
        Args:
            amount: 支付金额（必须为正数）
            order_id: 关联的订单ID（可选）
            description: 交易描述
            
        Returns:
            Transaction: 创建的交易记录
            
        Raises:
            ValueError: 金额无效或余额不足时抛出
        """
        amount = Decimal(str(amount))
        if amount <= 0:
            raise ValueError('支付金额必须大于0')
        if self.available_balance < amount:
            raise ValueError('余额不足')
        
        self.balance -= amount
        self.save(update_fields=['balance', 'updated_at'])
        
        return Transaction.objects.create(
            wallet=self,
            type=Transaction.TYPE_PAYMENT,
            amount=-amount,  # 支付为负数
            balance_after=self.balance,
            related_order_id=order_id,
            description=description
        )
    
    def receive_income(self, amount, order_id=None, description='收入'):
        """
        收入操作（跑腿员佣金）
        
        Args:
            amount: 收入金额（必须为正数）
            order_id: 关联的订单ID（可选）
            description: 交易描述
            
        Returns:
            Transaction: 创建的交易记录
            
        Raises:
            ValueError: 金额无效时抛出
        """
        amount = Decimal(str(amount))
        if amount <= 0:
            raise ValueError('收入金额必须大于0')
        
        self.balance += amount
        self.save(update_fields=['balance', 'updated_at'])
        
        return Transaction.objects.create(
            wallet=self,
            type=Transaction.TYPE_INCOME,
            amount=amount,
            balance_after=self.balance,
            related_order_id=order_id,
            description=description
        )
    
    def refund(self, amount, order_id=None, description='退款'):
        """
        退款操作
        
        Args:
            amount: 退款金额（必须为正数）
            order_id: 关联的订单ID（可选）
            description: 交易描述
            
        Returns:
            Transaction: 创建的交易记录
            
        Raises:
            ValueError: 金额无效时抛出
        """
        amount = Decimal(str(amount))
        if amount <= 0:
            raise ValueError('退款金额必须大于0')
        
        self.balance += amount
        self.save(update_fields=['balance', 'updated_at'])
        
        return Transaction.objects.create(
            wallet=self,
            type=Transaction.TYPE_REFUND,
            amount=amount,
            balance_after=self.balance,
            related_order_id=order_id,
            description=description
        )
    
    def request_withdraw(self, amount, description='提现申请'):
        """
        申请提现（冻结金额）
        
        Args:
            amount: 提现金额（必须为正数）
            description: 交易描述
            
        Returns:
            Transaction: 创建的交易记录
            
        Raises:
            ValueError: 金额无效或可用余额不足时抛出
        """
        amount = Decimal(str(amount))
        if amount <= 0:
            raise ValueError('提现金额必须大于0')
        if self.available_balance < amount:
            raise ValueError('可用余额不足')
        
        self.frozen += amount
        self.save(update_fields=['frozen', 'updated_at'])
        
        return Transaction.objects.create(
            wallet=self,
            type=Transaction.TYPE_WITHDRAW,
            amount=-amount,  # 提现为负数
            balance_after=self.balance,
            description=description,
            status=Transaction.STATUS_PENDING
        )
    
    def complete_withdraw(self, transaction):
        """
        完成提现（从余额中扣除冻结金额）
        
        Args:
            transaction: 提现交易记录
            
        Raises:
            ValueError: 交易状态无效时抛出
        """
        if transaction.type != Transaction.TYPE_WITHDRAW:
            raise ValueError('非提现交易')
        if transaction.status != Transaction.STATUS_PENDING:
            raise ValueError('交易状态无效')
        
        amount = abs(transaction.amount)
        self.balance -= amount
        self.frozen -= amount
        self.save(update_fields=['balance', 'frozen', 'updated_at'])
        
        transaction.status = Transaction.STATUS_COMPLETED
        transaction.balance_after = self.balance
        transaction.save(update_fields=['status', 'balance_after'])
    
    def cancel_withdraw(self, transaction):
        """
        取消提现（解冻金额）
        
        Args:
            transaction: 提现交易记录
            
        Raises:
            ValueError: 交易状态无效时抛出
        """
        if transaction.type != Transaction.TYPE_WITHDRAW:
            raise ValueError('非提现交易')
        if transaction.status != Transaction.STATUS_PENDING:
            raise ValueError('交易状态无效')
        
        amount = abs(transaction.amount)
        self.frozen -= amount
        self.save(update_fields=['frozen', 'updated_at'])
        
        transaction.status = Transaction.STATUS_CANCELLED
        transaction.save(update_fields=['status'])


class Transaction(models.Model):
    """
    交易记录模型
    记录所有影响余额的操作
    """
    # 交易类型
    TYPE_RECHARGE = 'recharge'    # 充值
    TYPE_PAYMENT = 'payment'      # 支付
    TYPE_INCOME = 'income'        # 收入（佣金）
    TYPE_REFUND = 'refund'        # 退款
    TYPE_WITHDRAW = 'withdraw'    # 提现
    
    TYPE_CHOICES = (
        (TYPE_RECHARGE, '充值'),
        (TYPE_PAYMENT, '支付'),
        (TYPE_INCOME, '收入'),
        (TYPE_REFUND, '退款'),
        (TYPE_WITHDRAW, '提现'),
    )
    
    # 交易状态（主要用于提现）
    STATUS_COMPLETED = 'completed'
    STATUS_PENDING = 'pending'
    STATUS_CANCELLED = 'cancelled'
    
    STATUS_CHOICES = (
        (STATUS_COMPLETED, '已完成'),
        (STATUS_PENDING, '处理中'),
        (STATUS_CANCELLED, '已取消'),
    )
    
    wallet = models.ForeignKey(
        Wallet,
        on_delete=models.CASCADE,
        related_name='transactions',
        verbose_name='钱包'
    )
    type = models.CharField(
        '交易类型',
        max_length=16,
        choices=TYPE_CHOICES
    )
    amount = models.DecimalField(
        '交易金额',
        max_digits=10,
        decimal_places=2,
        help_text='正数表示收入，负数表示支出'
    )
    balance_after = models.DecimalField(
        '交易后余额',
        max_digits=10,
        decimal_places=2
    )
    description = models.CharField(
        '交易描述',
        max_length=128,
        blank=True,
        default=''
    )
    related_order = models.ForeignKey(
        'orders.Order',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='transactions',
        verbose_name='关联订单'
    )
    status = models.CharField(
        '状态',
        max_length=16,
        choices=STATUS_CHOICES,
        default=STATUS_COMPLETED
    )
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'transactions'
        verbose_name = '交易记录'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.get_type_display()} {self.amount} - {self.created_at}'
