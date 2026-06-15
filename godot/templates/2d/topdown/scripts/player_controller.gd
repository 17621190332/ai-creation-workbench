extends CharacterBody2D
class_name TopdownPlayerController


## AI可配置参数 - 移动速度
@export var move_speed: float = 250.0
## AI可配置参数 - 冲刺速度倍率
@export var sprint_multiplier: float = 1.6
## AI可配置参数 - 最大生命值
@export var max_health: int = 100
## AI可配置参数 - 攻击伤害
@export var attack_damage: int = 25
## AI可配置参数 - 攻击速度
@export var attack_speed: float = 0.5
## AI可配置参数 - 交互范围
@export var interact_range: float = 64.0

# 状态变量
var current_health: int
var attack_cooldown: float = 0.0
var is_sprinting: bool = false
var look_direction: Vector2 = Vector2.DOWN

# 信号
signal health_changed(new_health: int)
signal player_died()
signal item_collected(item_data: Dictionary)
signal attack_performed(direction: Vector2)


func _ready() -> void:
	current_health = max_health
	# {{AI_INIT_CODE}}


func _physics_process(delta: float) -> void:
	# 更新攻击冷却
	if attack_cooldown > 0:
		attack_cooldown -= delta

	# 八方向移动
	var input_direction := Input.get_vector("move_left", "move_right", "move_up", "move_down")

	if input_direction != Vector2.ZERO:
		look_direction = input_direction.normalized()
		is_sprinting = Input.is_action_pressed("sprint")

		var speed = move_speed * (sprint_multiplier if is_sprinting else 1.0)
		velocity = input_direction * speed
	else:
		velocity = Vector2.ZERO

	# 攻击
	if Input.is_action_just_pressed("attack") and attack_cooldown <= 0:
		perform_attack(look_direction)

	# 交互
	if Input.is_action_just_pressed("interact"):
		perform_interact()

	# {{AI_PHYSICS_CODE}}

	move_and_slide()

	# 更新动画
	update_animation()


func perform_attack(direction: Vector2) -> void:
	attack_cooldown = attack_speed
	attack_performed.emit(direction)

	# 检测攻击范围内的敌人
	var space_state = get_world_2d().direct_space_state
	var query = PhysicsShapeQueryParameters2D.new()
	query.shape = CircleShape2D.new()
	query.shape.radius = 50.0
	query.transform = Transform2D(0, global_position + direction * 40)
	query.collision_mask = 4  # enemy layer

	var results = space_state.intersect_shape(query)
	for result in results:
		var collider = result.get("collider")
		if collider and collider.has_method("take_damage"):
			collider.take_damage(attack_damage)


func perform_interact() -> void:
	var space_state = get_world_2d().direct_space_state
	var query = PhysicsRayQueryParameters2D.create(
		global_position,
		global_position + look_direction * interact_range
	)
	query.collision_mask = 8  # interactable layer

	var result = space_state.intersect_ray(query)
	if result:
		var collider = result.get("collider")
		if collider and collider.has_method("interact"):
			collider.interact()


func take_damage(amount: int) -> void:
	current_health = max(0, current_health - amount)
	health_changed.emit(current_health)

	if current_health <= 0:
		die()


func heal(amount: int) -> void:
	current_health = min(max_health, current_health + amount)
	health_changed.emit(current_health)


func die() -> void:
	player_died.emit()
	queue_free()


func update_animation() -> void:
	# AI_CUSTOM_ANIMATION: 俯视视角动画状态机
	pass


# {{AI_CUSTOM_METHODS}}
