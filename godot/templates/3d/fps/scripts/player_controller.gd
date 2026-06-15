extends CharacterBody3D
class_name FPSPlayerController


## AI可配置参数 - 走路速度
@export var walk_speed: float = 5.0
## AI可配置参数 - 冲刺速度
@export var sprint_speed: float = 8.0
## AI可配置参数 - 蹲伏速度
@export var crouch_speed: float = 2.5
## AI可配置参数 - 跳跃力度
@export var jump_velocity: float = 4.5
## AI可配置参数 - 鼠标灵敏度
@export var mouse_sensitivity: float = 0.002
## AI可配置参数 - 最大生命值
@export var max_health: int = 100
## AI可配置参数 - 最大护甲值
@export var max_armor: int = 100
## AI可配置参数 - 视场角
@export var base_fov: float = 90.0
## AI可配置参数 - 瞄准视场角
@export var aim_fov: float = 60.0

# 状态变量
var current_health: int
var current_armor: int
var is_sprinting: bool = false
var is_crouching: bool = false
var is_aiming: bool = false
var current_speed: float

# 武器系统
var current_weapon: Node3D
var weapons: Array[Node3D] = []

# 物理
var gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")

# 相机引用
@onready var head: Node3D = $Head
@onready var camera: Camera3D = $Head/Camera3D
@onready var weapon_holder: Node3D = $Head/Camera3D/WeaponHolder

# 信号
signal health_changed(new_health: int)
signal armor_changed(new_armor: int)
signal player_died()
signal weapon_fired(weapon_data: Dictionary)
signal weapon_changed(weapon_name: String)


func _ready() -> void:
	current_health = max_health
	current_armor = 0

	# 锁定鼠标
	Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)

	# 初始化武器
	initialize_weapons()

	# {{AI_INIT_CODE}}


func _input(event: InputEvent) -> void:
	# 鼠标视角控制
	if event is InputEventMouseMotion and Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED:
		rotate_y(-event.relative.x * mouse_sensitivity)
		head.rotate_x(-event.relative.y * mouse_sensitivity)
		head.rotation.x = clamp(head.rotation.x, deg_to_rad(-90), deg_to_rad(90))

	# 鼠标滚轮切换武器
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			cycle_weapon(1)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			cycle_weapon(-1)


func _physics_process(delta: float) -> void:
	# 应用重力
	if not is_on_floor():
		velocity.y -= gravity * delta

	# 冲刺/蹲伏检测
	is_sprinting = Input.is_action_pressed("sprint") and not is_crouching
	is_crouching = Input.is_action_pressed("crouch") and is_on_floor()
	is_aiming = Input.is_action_pressed("aim")

	# 计算速度
	if is_sprinting:
		current_speed = sprint_speed
	elif is_crouching:
		current_speed = crouch_speed
	else:
		current_speed = walk_speed

	# 移动输入
	var input_dir := Input.get_vector("move_left", "move_right", "move_forward", "move_backward")
	var direction := (transform.basis * Vector3(input_dir.x, 0, input_dir.y)).normalized()

	if direction:
		velocity.x = direction.x * current_speed
		velocity.z = direction.z * current_speed
	else:
		velocity.x = move_toward(velocity.x, 0, current_speed)
		velocity.z = move_toward(velocity.z, 0, current_speed)

	# 跳跃
	if Input.is_action_just_pressed("jump") and is_on_floor():
		velocity.y = jump_velocity

	# 射击
	if Input.is_action_pressed("fire"):
		fire_weapon()

	# 换弹
	if Input.is_action_just_pressed("reload"):
		reload_weapon()

	# 交互
	if Input.is_action_just_pressed("interact"):
		perform_interact()

	# 更新相机 FOV（瞄准时缩放）
	var target_fov = aim_fov if is_aiming else base_fov
	camera.fov = lerp(camera.fov, target_fov, 10.0 * delta)

	# {{AI_PHYSICS_CODE}}

	move_and_slide()


func initialize_weapons() -> void:
	# AI_CUSTOM_WEAPONS: 初始化武器列表
	pass


func fire_weapon() -> void:
	if current_weapon and current_weapon.has_method("fire"):
		current_weapon.fire()
		weapon_fired.emit({"weapon": current_weapon.name, "position": global_position})


func reload_weapon() -> void:
	if current_weapon and current_weapon.has_method("reload"):
		current_weapon.reload()


func cycle_weapon(direction: int) -> void:
	# AI_CUSTOM_WEAPON_CYCLE: 切换武器
	pass


func perform_interact() -> void:
	var space_state = get_world_3d().direct_space_state
	var query = PhysicsRayQueryParameters3D.create(
		camera.global_position,
		camera.global_position - camera.global_basis.z * 3.0
	)
	query.collision_mask = 32  # interactable layer

	var result = space_state.intersect_ray(query)
	if result:
		var collider = result.get("collider")
		if collider and collider.has_method("interact"):
			collider.interact()


func take_damage(amount: int) -> void:
	# 护甲减伤
	if current_armor > 0:
		var armor_absorb = min(current_armor, int(amount * 0.5))
		current_armor -= armor_absorb
		amount -= armor_absorb
		armor_changed.emit(current_armor)

	current_health = max(0, current_health - amount)
	health_changed.emit(current_health)

	if current_health <= 0:
		die()


func heal(amount: int) -> void:
	current_health = min(max_health, current_health + amount)
	health_changed.emit(current_health)


func add_armor(amount: int) -> void:
	current_armor = min(max_armor, current_armor + amount)
	armor_changed.emit(current_armor)


func die() -> void:
	player_died.emit()
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	queue_free()


func _exit_tree() -> void:
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)


# {{AI_CUSTOM_METHODS}}
