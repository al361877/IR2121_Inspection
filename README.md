<h1 align="center">
    TurtleInspector 🐢🕵️
  <br>
  <br>
  <img src="./assets/waffle_inspector.jpeg" alt="logo del proyecto" width="300">
  <br>
  <br>
</h1>
<p align="center" style="font-size: 1.2rem;">

> ##  Este repositorio forma parte de una practica del laboratorio de la asignatura **IR2121: Robótica Móvil** del grado de Inteligencia Robotica de la universitat Jaume I. 


##  El problema

Últimamente los profesores se dejan las luces de las aulas encedidas y las puertas abiertas. Además los alumnos llenan las basuras y el equipo de limpieza no da abasto.

## La solución
Enviar un robot de reconocimiento (en este caso un **TurtleBot3**) a las puertas de las aulas y a las zonas de basura para:

- 📸 Tomar una fotografía del estado de la zona.
- 🚪 Comprobar si se han dejado la puerta abierta.
- 💡 Detectar si se han dejado las luces encendidas.

---

## Procedimiento (Simulación)

Para validar la tarea de inspección, primero realizaremos las pruebas en un entorno simulado. Abre **tres terminales distintas** y ejecuta los siguientes pasos en orden:

### 1. Lanzar el entorno de simulación
En la **Terminal 1**, inicia Gazebo con el mundo y el robot:


```
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1
export TURTLEBOT3_MODEL=waffle_pi
chmod +x *.bash
./launch_sim.bash
```

### 2. Lanzar la navegación (Nav2)

En la **Terminal 2**, levanta los nodos de localización y navegación autónoma:

```
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1
export TURTLEBOT3_MODEL=waffle_pi
./navigation_launch.bash 
```


### 3. Compilar y ejecutar el nodo inspector

En la **Terminal 3**, compila el espacio de trabajo, carga el entorno y lanza el nodo encargado de enviar las metas de inspección:

```
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1
export TURTLEBOT3_MODEL=waffle_pi
colcon build
source install/setup.bash
ros2 run inspection_py_pkg publish_goal_pose es
```

> El argumento del nodo **[es]** corresponde al idioma en los que está traducido el nodo: ("es" = español, "en" = ingles, "cat" = catalan)


## Procedimiento (Robot real)

Tras conectarnos al robot y lanzar los debidos bring ups, tenemos que lanzar en nuestro ordenardor.


### 1. Lanzar la navegación (Nav2)

En la **Terminal 2**, levanta los nodos de localización y navegación autónoma:

```
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=0
export TURTLEBOT3_MODEL=burger
export ROS_DOMAIN_ID=25
ros2 launch turtlebot3_navigation2 navigation2.launch.py map:=./TD_n1.yaml
```


### 2. Compilar y ejecutar el nodo inspector

En la **Terminal 3**, compila el espacio de trabajo, carga el entorno y lanza el nodo encargado de enviar las metas de inspección:

```
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=0
export TURTLEBOT3_MODEL=burger
export ROS_DOMAIN_ID=25
colcon build
source install/setup.bash
ros2 run inspection_py_pkg publish_goal_pose es
```

> El argumento del nodo **[es]** corresponde al idioma en los que está traducido el nodo: ("es" = español, "en" = ingles, "cat" = catalan)
