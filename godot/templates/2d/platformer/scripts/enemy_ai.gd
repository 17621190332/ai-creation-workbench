extends CharacterBody2D
class_name EnemyAI


## AI可配置参数 - 巡逻速度
@export var patrol_speed: float = 100.0
## AI可配置参数 - 检测范围
@export var detection_range: float = 200.0
## AI可配置参数 - 攻击范围
@export var attack_range: float = 50.0
## AI可配置参数 - 最大生命值
@export var max_health: int = 50
## AI可配置参数 - 伤害
@export var damage: int = 10
## AI可配置参数 - 巡逻方向
@export var patrol_direction: float = -1.0
## AI可配置参数 - 巡逻距离
@export var patrol_distance: float = 150.0

# 状态变量
var current_health: int
var player: Node2D
var state: String = "patrol"
var patrol_start_position: Vector2
var attack_cooldown: float = 0.0
var gravity: float = ProjectSettings.get_setting("physics/2d/default_gravity")

# 状态枚举
enum State { PATROL, CHASE, ATTACK, STUNNED, DEAD }


func _ready() -> void:
	current_health = max_health
	patrol_start_position = global_position
	player = get_tree().get_first_node_in_group("player")
	# {{AI_INIT_CODE}}


func _physics_process(delta: float) -> void:
	if state == "dead":
		return

	# 应用重力
	if not is_on_floor():
		velocity.y += gravity * delta

	# 更新攻击冷却
	if attack_cooldown > 0:
		attack_cooldown -= delta

	# 状态机
	match state:
		"patrol":
			patrol_behavior(delta)
		"chase":
			chase_behavior(delta)
		"attack":
			attack_behavior(delta)
		"stunned":
			stunned_behavior(delta)

	# {{AI_PHYSICS_CODE}}

	move_and_slide()

	# 更新朝向
	if velocity.x != 0:
		$EnemySprite.scale.x = sign(velocity.x)


func patrol_behavior(delta: float) -> void:
	# {{AI_PATROL_CODE}}
	velocity.x = patrol_direction * patrol_speed

	# 到达巡逻边界时转向
	if abs(global_position.x - patrol_start_position.x) >= patrol_distance:
		patrol_direction *= -1
		patrol_start_position = global_position

	# 检测玩家是否进入检测范围
	if player and global_position.distance_to(player.global_position) <= detection_range:
		change_state("chase")


func chase_behavior(delta: float) -> void:
	# {{AI_CHASE_CODE}}
	if not player:
		change_state("patrol")
		return

	var direction = sign(player.global_position.x - global_position.x)
	velocity.x = direction * patrol_speed * 1.5

	var distance = global_position.distance_to(player.global_position)

	# 进入攻击范围
	if distance <= attack_range:
		change_state("attack")
	# 超出检测范围，返回巡逻
	elif distance > detection_range * 1.5:
		change_state("patrol")


func attack_behavior(delta: float) -> void:
	# {{AI_ATTACK_CODE}}
	if not player:
		change_state("patrol")
		return

	if attack_cooldown > 0:
		return

	var distance = global_position.distance_to(player.global_position)

	# 超出攻击范围
	if distance > attack_range:
		change_state("chase")
		return

	# 执行攻击
	attack_cooldown = 1.0
	if player.has_method("take_damage"):
		player.take_damage(damage)

	# 攻击动画
	modulate = Color.RED
	await get_tree().create_timer(0.2).timeout
	modulate = Color.WHITE


func stunned_behavior(delta: float) -> void:
	velocity.x = move_toward(velocity.x, 0, 10 * delta)

	await get_tree().create_timer(0.5).timeout
	change_state("patrol")


func change_state(new_state: String) -> void:
	state = new_state


func take_damage(amount: int) -> void:
	current_health = max(0, current_health - amount)

	# 受伤闪烁
	modulate = Color.RED
	await get_tree().create_timer(0.1).timeout
	modulate = Color.WHITE

	if current_health <= 0:
		die()
	else:
		change_state("stunned")


func die() -> void:
	state = "dead"
	set_physics_process(false)
	# 死亡动画
	var tween = create_tween()
	tween.tween_property(self, "modulate:a", 0.0, 0.3)
	tween.tween_callback(queue_free)


# {{AI_CUSTOM_METHODS}}
