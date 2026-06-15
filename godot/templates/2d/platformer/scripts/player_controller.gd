extends CharacterBody2D
class_name PlayerController


## AI可配置参数 - 移动速度
@export var move_speed: float = 300.0
## AI可配置参数 - 跳跃力度
@export var jump_velocity: float = -450.0
## AI可配置参数 - 加速度
@export var acceleration: float = 20.0
## AI可配置参数 - 摩擦力
@export var friction: float = 20.0
## AI可配置参数 - 最大生命值
@export var max_health: int = 100
## AI可配置参数 - 攻击伤害
@export var attack_damage: int = 10

# 当前状态
var current_health: int
var is_attacking: bool = false
var is_dashing: bool = false
var dash_cooldown: float = 0.0
var facing_direction: float = 1.0

# 物理常量
var gravity: float = ProjectSettings.get_setting("physics/2d/default_gravity")

# 信号
signal health_changed(new_health: int)
signal player_died()
signal coin_collected(amount: int)
signal attack_performed()


func _ready() -> void:
	current_health = max_health
	# {{AI_INIT_CODE}}


func _physics_process(delta: float) -> void:
	# 应用重力
	if not is_on_floor():
		velocity.y += gravity * delta

	# 更新 dash 冷却
	if dash_cooldown > 0:
		dash_cooldown -= delta

	# 水平移动
	var direction := Input.get_axis("move_left", "move_right")
	if direction:
		velocity.x = move_toward(velocity.x, direction * move_speed, acceleration * delta)
		facing_direction = direction
	else:
		velocity.x = move_toward(velocity.x, 0, friction * delta)

	# 跳跃
	if Input.is_action_just_pressed("jump") and is_on_floor():
		velocity.y = jump_velocity

	# 冲刺
	if Input.is_action_just_pressed("dash") and dash_cooldown <= 0:
		perform_dash()

	# 攻击
	if Input.is_action_just_pressed("attack") and not is_attacking:
		perform_attack()

	# {{AI_PHYSICS_CODE}}

	move_and_slide()

	# 更新动画状态
	update_animation()


func perform_dash() -> void:
	is_dashing = true
	dash_cooldown = 1.0
	velocity.x = facing_direction * move_speed * 2.0

	# 短暂无敌
	set_collision_layer_value(3, false)

	await get_tree().create_timer(0.15).timeout
	is_dashing = false
	set_collision_layer_value(3, true)


func perform_attack() -> void:
	is_attacking = true
	attack_performed.emit()

	# 检测攻击范围内的敌人
	var attack_area = $AttackArea if has_node("AttackArea") else null
	if attack_area:
		for body in attack_area.get_overlapping_bodies():
			if body.has_method("take_damage"):
				body.take_damage(attack_damage)

	await get_tree().create_timer(0.3).timeout
	is_attacking = false


func take_damage(amount: int) -> void:
	if is_dashing:
		return

	current_health = max(0, current_health - amount)
	health_changed.emit(current_health)

	# 受伤闪烁效果
	modulate = Color.RED
	await get_tree().create_timer(0.1).timeout
	modulate = Color.WHITE

	if current_health <= 0:
		die()


func heal(amount: int) -> void:
	current_health = min(max_health, current_health + amount)
	health_changed.emit(current_health)


func collect_coin(amount: int = 1) -> void:
	coin_collected.emit(amount)


func die() -> void:
	player_died.emit()
	set_physics_process(false)
	# 死亡动画
	var tween = create_tween()
	tween.tween_property(self, "modulate:a", 0.0, 0.5)
	tween.tween_callback(queue_free)


func update_animation() -> void:
	# AI_CUSTOM_ANIMATION: 替换为实际的动画状态机
	# if animated_sprite:
	#     if not is_on_floor():
	#         animated_sprite.play("jump")
	#     elif abs(velocity.x) > 10:
	#         animated_sprite.play("run")
	#     else:
	#         animated_sprite.play("idle")
	pass


# {{AI_CUSTOM_METHODS}}
