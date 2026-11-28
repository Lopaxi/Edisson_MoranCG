import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { DatePipe } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { DatePickerModule } from 'primeng/datepicker';
import { DialogModule } from 'primeng/dialog';
import { InputTextModule } from 'primeng/inputtext';
import { MessageService } from 'primeng/api';
import { SelectModule } from 'primeng/select';
import { TableModule } from 'primeng/table';
import { ToastModule } from 'primeng/toast';
import { ButtonModule } from 'primeng/button';

interface Programa {
  id: number;
  nombre: string;
}

interface Estudiante {
  id: number;
  codigo_estudiante: string;
  nombres: string;
  apellidos: string;
  fecha_nacimiento: string;
  genero: string;
  programa_academico_id: number;
  programa_academico: string;
  direccion: string | null;
  telefono: string | null;
}

@Component({
  imports: [
    DatePipe,
    ReactiveFormsModule,
    DatePickerModule,
    DialogModule,
    InputTextModule,
    SelectModule,
    TableModule,
    ToastModule,
    ButtonModule,
  ],
  providers: [MessageService],
  selector: 'app-root',
  styleUrl: './app.css',
  templateUrl: './app.html',
})
export class App implements OnInit {
  private readonly http = inject(HttpClient);
  private readonly formBuilder = inject(FormBuilder);
  private readonly messages = inject(MessageService);
  private readonly apiUrl = 'http://localhost:8000/api';

  readonly generos = [
    { label: 'Femenino', value: 'Femenino' },
    { label: 'Masculino', value: 'Masculino' },
    { label: 'Otro', value: 'Otro' },
    { label: 'Prefiero no decirlo', value: 'Prefiero no decirlo' },
  ];
  readonly maxDate = new Date();
  readonly formulario = this.formBuilder.group({
    codigo_estudiante: ['', [Validators.required, Validators.pattern(/^\d+$/)]],
    nombres: ['', Validators.required],
    apellidos: ['', Validators.required],
    fecha_nacimiento: [null as Date | null, Validators.required],
    genero: ['', Validators.required],
    programa_academico_id: [null as number | null, Validators.required],
    direccion: [''],
    telefono: ['', Validators.pattern(/^\d*$/)],
  });

  estudiantes: Estudiante[] = [];
  programas: Programa[] = [];
  dialogVisible = false;
  guardando = false;
  estudianteId: number | null = null;

  ngOnInit(): void {
    this.cargarProgramas();
    this.cargarEstudiantes();
  }

  abrirNuevo(): void {
    this.estudianteId = null;
    this.formulario.reset({
      codigo_estudiante: '',
      nombres: '',
      apellidos: '',
      fecha_nacimiento: null,
      genero: '',
      programa_academico_id: null,
      direccion: '',
      telefono: '',
    });
    this.dialogVisible = true;
  }

  editar(estudiante: Estudiante): void {
    this.estudianteId = estudiante.id;
    this.formulario.patchValue({
      codigo_estudiante: estudiante.codigo_estudiante,
      nombres: estudiante.nombres,
      apellidos: estudiante.apellidos,
      fecha_nacimiento: new Date(`${estudiante.fecha_nacimiento}T00:00:00`),
      genero: estudiante.genero,
      programa_academico_id: estudiante.programa_academico_id,
      direccion: estudiante.direccion ?? '',
      telefono: estudiante.telefono ?? '',
    });
    this.dialogVisible = true;
  }

  guardar(): void {
    this.formulario.markAllAsTouched();
    if (this.formulario.invalid || this.guardando) return;

    const value = this.formulario.getRawValue();
    const fecha = value.fecha_nacimiento;
    if (!fecha) return;

    const payload = {
      ...value,
      fecha_nacimiento: this.formatDate(fecha),
      programa_academico_id: value.programa_academico_id,
      direccion: value.direccion || null,
      telefono: value.telefono || null,
    };
    const request = this.estudianteId
      ? this.http.put<Estudiante>(`${this.apiUrl}/estudiantes/${this.estudianteId}`, payload)
      : this.http.post<Estudiante>(`${this.apiUrl}/estudiantes`, payload);

    this.guardando = true;
    request.subscribe({
      next: () => {
        this.guardando = false;
        this.dialogVisible = false;
        this.messages.add({
          severity: 'success',
          summary: 'Listo',
          detail: this.estudianteId ? 'Estudiante actualizado.' : 'Estudiante registrado.',
        });
        this.cargarEstudiantes();
      },
      error: (error: unknown) => {
        this.guardando = false;
        this.messages.add({
          severity: 'error',
          summary: 'No se pudo guardar',
          detail: this.errorDetail(error, 'Verifica la conexión con el servidor.'),
        });
      },
    });
  }

  eliminar(estudiante: Estudiante): void {
    if (!window.confirm(`¿Eliminar a ${estudiante.nombres} ${estudiante.apellidos}?`)) return;
    this.http.delete(`${this.apiUrl}/estudiantes/${estudiante.id}`).subscribe({
      next: () => {
        this.messages.add({ severity: 'success', summary: 'Listo', detail: 'Estudiante eliminado.' });
        this.cargarEstudiantes();
      },
      error: (error: unknown) => {
        this.messages.add({
          severity: 'error',
          summary: 'No se pudo eliminar',
          detail: this.errorDetail(error, 'Verifica la conexión con el servidor.'),
        });
      },
    });
  }

  private cargarProgramas(): void {
    this.http.get<Programa[]>(`${this.apiUrl}/programas`).subscribe({
      next: (programas) => (this.programas = programas),
      error: () =>
        this.messages.add({
          severity: 'error',
          summary: 'Error de conexión',
          detail: 'No fue posible cargar los programas académicos.',
        }),
    });
  }

  private cargarEstudiantes(): void {
    this.http.get<Estudiante[]>(`${this.apiUrl}/estudiantes`).subscribe({
      next: (estudiantes) => (this.estudiantes = estudiantes),
      error: () =>
        this.messages.add({
          severity: 'error',
          summary: 'Error de conexión',
          detail: 'No fue posible cargar los estudiantes.',
        }),
    });
  }

  private formatDate(date: Date): string {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    return `${year}-${month}-${day}`;
  }

  private errorDetail(error: unknown, fallback: string): string {
    if (!(error instanceof HttpErrorResponse)) return fallback;
    const detail: unknown = error.error?.detail;
    if (typeof detail === 'string') return detail;
    if (Array.isArray(detail)) {
      const messages = detail
        .map((item: unknown) =>
          item && typeof item === 'object' && 'msg' in item && typeof item.msg === 'string'
            ? item.msg
            : null,
        )
        .filter((message): message is string => message !== null);
      if (messages.length) return messages.join(' ');
    }
    return fallback;
  }
}
